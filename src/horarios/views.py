"""Vistas del módulo de horarios (HU10 / SIPAD-32 y HU11 / SIPAD-33)."""
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from disponibilidad.models import DIAS

from .forms import GenerarHorarioForm, ReglaAsignacionForm
from .models import Horario, ReglaAsignacion
from .motor.choques import detectar_choques_horario
from .motor.generador import generar_propuesta_horario
from .services import alternar_estado_regla_servicio, enviar_horario_a_revision_servicio


def es_gestor_horarios(user):
    """Permite gestionar horarios a Coordinador académico, Director de carrera o Administrador."""
    if not user.is_authenticated:
        return False
    if user.is_superuser:
        return True
    return user.groups.filter(
        name__in=["Coordinador académico", "Director de carrera", "Administrador"]
    ).exists()


def _construir_contexto_calendario_y_choques(horario_seleccionado):
    """Prepara las asignaciones, matriz semanal tipo calendario y alertas de choques (HU11)."""
    asignaciones = []
    choques = []
    ids_en_choque = set()
    calendario_dias = []

    if horario_seleccionado is not None:
        asignaciones = list(
            horario_seleccionado.asignaciones.select_related(
                "paralelo__demanda__curso",
                "docente",
                "recurso",
            ).order_by(
                "dia_semana",
                "hora_inicio",
                "paralelo__demanda__curso__codigo",
                "paralelo__codigo",
            )
        )
        choques = detectar_choques_horario(horario_seleccionado, incluir_vigentes_periodo=True)
        for choque in choques:
            if choque.asignacion_a_id:
                ids_en_choque.add(choque.asignacion_a_id)
            if choque.asignacion_b_id:
                ids_en_choque.add(choque.asignacion_b_id)

        for asig in asignaciones:
            asig.tiene_choque = asig.id in ids_en_choque

        por_dia = {codigo: [] for codigo, _ in DIAS}
        for asig in asignaciones:
            por_dia.setdefault(asig.dia_semana, []).append(asig)

        calendario_dias = [
            {
                "codigo": codigo,
                "nombre": nombre,
                "bloques": por_dia.get(codigo, []),
            }
            for codigo, nombre in DIAS
        ]

    return {
        "asignaciones": asignaciones,
        "choques": choques,
        "total_choques": len(choques),
        "tiene_choques": bool(choques),
        "ids_en_choque": ids_en_choque,
        "calendario_dias": calendario_dias,
    }


@login_required
@user_passes_test(es_gestor_horarios)
def generar_propuesta_view(request):
    """Pantalla principal de propuestas de horario: generación (HU10), calendario con choques (HU11) y envío a revisión."""
    resultado = None
    horario_seleccionado = None

    horario_id = request.GET.get("horario_id", "").strip()
    if horario_id.isdecimal():
        horario_seleccionado = get_object_or_404(
            Horario.objects.select_related("periodo", "carrera"),
            pk=int(horario_id),
        )

    if request.method == "POST":
        form = GenerarHorarioForm(request.POST)
        if form.is_valid():
            resultado = generar_propuesta_horario(
                periodo=form.cleaned_data["periodo"],
                carrera=form.cleaned_data["carrera"],
                usuario=request.user,
                observacion=form.cleaned_data["observacion"],
            )
            horario_seleccionado = resultado.horario
            messages.success(
                request,
                f"Propuesta generada en estado {resultado.horario.estado} "
                f"(v{resultado.horario.version}): {resultado.paralelos_asignados} de "
                f"{resultado.total_paralelos} paralelos asignados ({resultado.porcentaje_asignacion:.2f}%).",
            )
    else:
        initial = {}
        if horario_seleccionado:
            initial = {
                "periodo": horario_seleccionado.periodo_id,
                "carrera": horario_seleccionado.carrera_id,
            }
        form = GenerarHorarioForm(initial=initial)

    contexto_cal = _construir_contexto_calendario_y_choques(horario_seleccionado)
    versiones_recientes = Horario.objects.select_related("periodo", "carrera").order_by("-id")[:15]

    return render(
        request,
        "horarios/generar.html",
        {
            "form": form,
            "resultado": resultado,
            "horario": horario_seleccionado,
            "versiones_recientes": versiones_recientes,
            **contexto_cal,
        },
    )


@login_required
@user_passes_test(es_gestor_horarios)
def calendario_horario_view(request, horario_id: int):
    """Vista calendario dedicada de un horario con resaltado en rojo de choques (HU11 / RF11)."""
    horario_seleccionado = get_object_or_404(
        Horario.objects.select_related("periodo", "carrera"),
        pk=horario_id,
    )
    form = GenerarHorarioForm(
        initial={
            "periodo": horario_seleccionado.periodo_id,
            "carrera": horario_seleccionado.carrera_id,
        }
    )
    contexto_cal = _construir_contexto_calendario_y_choques(horario_seleccionado)
    versiones_recientes = Horario.objects.select_related("periodo", "carrera").order_by("-id")[:15]

    return render(
        request,
        "horarios/generar.html",
        {
            "form": form,
            "resultado": None,
            "horario": horario_seleccionado,
            "versiones_recientes": versiones_recientes,
            **contexto_cal,
        },
    )


@login_required
@user_passes_test(es_gestor_horarios)
@require_POST
def enviar_revision_view(request, horario_id: int):
    """Envía a aprobación (En revisión) el horario solo si no tiene choques (HU11 / RF11)."""
    res = enviar_horario_a_revision_servicio(horario_id=horario_id, usuario=request.user)
    if res["enviado"]:
        messages.success(request, res["motivo"])
    else:
        messages.error(request, res["motivo"])

    return redirect(f"{reverse('horarios:index')}?horario_id={horario_id}")


@login_required
@user_passes_test(es_gestor_horarios)
def reglas_asignacion_view(request, regla_id: int | None = None):
    """Pantalla para parametrizar prioridades y restricciones del generador sin tocar código (HU16 / RF17)."""
    from auditoria.services import registrar_auditoria

    regla_editando = None
    if regla_id is not None:
        regla_editando = get_object_or_404(ReglaAsignacion, pk=regla_id)

    if request.method == "POST":
        form = ReglaAsignacionForm(request.POST, instance=regla_editando)
        if form.is_valid():
            es_nueva = form.instance.pk is None
            regla = form.save()
            registrar_auditoria(
                request.user,
                "regla_asignacion",
                regla.pk,
                "CREAR" if es_nueva else "EDITAR",
                f"Parametrización de regla {regla} (activa={regla.activa}).",
            )
            messages.success(
                request,
                f"Regla '{regla.codigo}' guardada correctamente. Los cambios aplicarán en la siguiente generación de horario.",
            )
            return redirect("horarios:reglas")
    else:
        form = ReglaAsignacionForm(instance=regla_editando)

    reglas = list(
        ReglaAsignacion.objects.select_related("periodo", "carrera")
        .order_by("codigo", "periodo__codigo", "carrera__nombre", "id")
    )

    return render(
        request,
        "horarios/reglas.html",
        {
            "form": form,
            "regla_editando": regla_editando,
            "reglas": reglas,
        },
    )


@login_required
@user_passes_test(es_gestor_horarios)
@require_POST
def toggle_regla_asignacion_view(request, regla_id: int):
    """Activa o desactiva una regla del generador sin cambiar código (HU16 / RF17)."""
    res = alternar_estado_regla_servicio(regla_id=regla_id, usuario=request.user)
    if res["actualizada"]:
        messages.success(request, res["motivo"])
    else:
        messages.error(request, res["motivo"])
    return redirect("horarios:reglas")
