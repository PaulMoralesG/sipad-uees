"""Vistas del módulo de horarios (HU10 / SIPAD-32 y HU11 / SIPAD-33)."""
from urllib.parse import urlencode

from seguridad.permisos import ROLES_REGLAS_LECTURA, tiene_rol

from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from disponibilidad.models import DIAS

from .forms import GenerarHorarioForm
from .models import Horario
from .motor.choques import detectar_choques_horario
from .motor.generador import generar_propuesta_horario
from .services import enviar_horario_a_revision_servicio, puede_enviar_a_revision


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
    """Pantalla para generar y consultar propuestas de horario en estado Borrador (HU10)."""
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
            messages.success(
                request,
                f"Propuesta generada en estado {resultado.horario.estado} "
                f"(v{resultado.horario.version}): {resultado.paralelos_asignados} de "
                f"{resultado.total_paralelos} paralelos asignados ({resultado.porcentaje_asignacion:.2f}%).",
            )
            consulta = urlencode({"horario_id": resultado.horario.pk})
            return redirect(f"{reverse('horarios:index')}?{consulta}")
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
            "puede_consultar_reglas": tiene_rol(request.user, ROLES_REGLAS_LECTURA),
            "resultado": horario_seleccionado.resultado_generacion if horario_seleccionado else None,
            "horario": horario_seleccionado,
            "versiones_recientes": versiones_recientes,
            "puede_enviar_revision": puede_enviar_a_revision(request.user),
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
            "resultado": horario_seleccionado.resultado_generacion,
            "horario": horario_seleccionado,
            "versiones_recientes": versiones_recientes,
            "puede_enviar_revision": puede_enviar_a_revision(request.user),
            **contexto_cal,
        },
    )


@login_required
@require_POST
def enviar_revision_view(request, horario_id: int):
    """Envía a aprobación (En revisión) el horario solo si no tiene choques (HU11 / RF11).

    SIPAD-53: solo Coordinación académica (o Administración) puede enviar; el Director
    de carrera recibe 403 porque su paso es aprobar o rechazar.
    """
    if not puede_enviar_a_revision(request.user):
        raise PermissionDenied("Solo el Coordinador académico puede enviar horarios a revisión.")
    res = enviar_horario_a_revision_servicio(horario_id=horario_id, usuario=request.user)
    if res["enviado"]:
        messages.success(request, res["motivo"])
    else:
        messages.error(request, res["motivo"])

    return redirect(f"{reverse('horarios:index')}?horario_id={horario_id}")
