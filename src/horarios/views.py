"""Vistas del módulo de horarios (HU10 / SIPAD-32 y HU11 / SIPAD-33)."""
from urllib.parse import urlencode

from seguridad.permisos import ROLES_REGLAS_LECTURA, exige_rol, tiene_rol

from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from . import aprobacion
from .calendario import armar_semana, detallar_choques, niveles_por_curso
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
    """Asignaciones del horario marcadas con sus choques (HU11)."""
    asignaciones = []
    choques = []
    ids_en_choque = set()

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

    return {
        "asignaciones": asignaciones,
        "choques": choques,
        "total_choques": len(choques),
        "tiene_choques": bool(choques),
        "ids_en_choque": ids_en_choque,
    }


def _horarios_para_selector(horario):
    """Versiones consultables de las carreras del mismo período."""
    return (
        Horario.objects.filter(periodo_id=horario.periodo_id)
        .select_related("carrera")
        .order_by("carrera__nombre", "-version", "pk")
    )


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
    """Calendario semanal de un horario con sus choques en rojo (HU11 / RF11, SIPAD-120)."""
    horario = get_object_or_404(
        Horario.objects.select_related("periodo", "carrera"),
        pk=horario_id,
    )
    elegido = request.GET.get("horario", "").strip()
    if elegido.isdecimal() and int(elegido) != horario.pk:
        otro = get_object_or_404(Horario, pk=int(elegido), periodo_id=horario.periodo_id)
        return redirect("horarios:calendario", otro.pk)

    contexto_cal = _construir_contexto_calendario_y_choques(horario)
    filas_choques, mensajes = detallar_choques(horario, contexto_cal["choques"])
    for asig in contexto_cal["asignaciones"]:
        asig.mensajes_choque = mensajes.get(asig.pk, [])

    por_curso = niveles_por_curso(horario.carrera)
    niveles = sorted({n for grupo in por_curso.values() for n in grupo})
    nivel = request.GET.get("nivel", "").strip()
    nivel = int(nivel) if nivel.isdecimal() and int(nivel) in niveles else None
    visibles = [
        a for a in contexto_cal["asignaciones"]
        if nivel is None or nivel in por_curso.get(a.paralelo.demanda.curso_id, ())
    ]

    return render(
        request,
        "horarios/calendario.html",
        {
            "horario": horario,
            "horarios_periodo": _horarios_para_selector(horario),
            "niveles": niveles,
            "nivel": nivel,
            "filas_choques": filas_choques,
            "choques_ocultos": any(a.tiene_choque for a in contexto_cal["asignaciones"] if a not in visibles),
            "puede_enviar_revision": puede_enviar_a_revision(request.user),
            **armar_semana(visibles),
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

    if request.POST.get("origen") == "calendario":
        return redirect("horarios:calendario", horario_id)
    return redirect(f"{reverse('horarios:index')}?horario_id={horario_id}")


@login_required
@exige_rol(*aprobacion.ROLES_CONSULTA)
def aprobacion_lista_view(request):
    """Horarios En revisión o Aprobados que esperan una decisión (HU13 / SIPAD-127)."""
    horarios = aprobacion.horarios_por_atender()
    for horario in horarios:
        horario.envio = aprobacion.quien_envio(horario)
    return render(request, "horarios/aprobacion_lista.html", {"horarios": horarios})


@login_required
@exige_rol(*aprobacion.ROLES_CONSULTA)
def aprobacion_detalle_view(request, horario_id: int):
    """Detalle de un horario con sus choques y los botones que su rol puede usar."""
    horario = get_object_or_404(Horario.objects.select_related("periodo", "carrera"), pk=horario_id)
    contexto_cal = _construir_contexto_calendario_y_choques(horario)
    filas_choques, mensajes = detallar_choques(horario, contexto_cal["choques"])
    for asig in contexto_cal["asignaciones"]:
        asig.mensajes_choque = mensajes.get(asig.pk, [])
    acciones = aprobacion.acciones_disponibles(request.user, horario)
    return render(
        request,
        "horarios/aprobacion_detalle.html",
        {
            "horario": horario,
            "acciones": acciones,
            "sin_acciones": aprobacion.explicar_sin_acciones(request.user, horario),
            "envio": aprobacion.quien_envio(horario),
            "versiones": aprobacion.versiones(horario),
            "filas_choques": filas_choques,
            "total_paralelos": len({a.paralelo_id for a in contexto_cal["asignaciones"]}),
            "error_observacion": request.session.pop("error_observacion", ""),
            **armar_semana(contexto_cal["asignaciones"]),
            **contexto_cal,
        },
    )


@login_required
@exige_rol(*aprobacion.ROLES_CONSULTA)
@require_POST
def aprobacion_accion_view(request, horario_id: int, accion: str):
    """Aprobar, rechazar, publicar, enviar o crear una versión nueva del horario."""
    horario = get_object_or_404(Horario, pk=horario_id)
    ok, mensaje = aprobacion.ejecutar(accion, horario, request.user, request.POST.get("observacion", ""))
    if ok:
        messages.success(request, mensaje)
    elif accion == "rechazar" and "observación es obligatoria" in mensaje:
        request.session["error_observacion"] = mensaje
    else:
        messages.error(request, mensaje)
    return redirect("horarios:aprobacion_detalle", horario.pk)
