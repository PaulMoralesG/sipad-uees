"""Vistas del módulo de horarios (HU10 / SIPAD-32 y HU11 / SIPAD-33)."""
from urllib.parse import urlencode

from seguridad.permisos import ROLES_CATALOGO, ROLES_HORARIO_PUBLICADO, ROLES_REGLAS_LECTURA, exige_rol, tiene_rol

from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.exceptions import PermissionDenied
from django.http import FileResponse, Http404, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_GET, require_POST

from . import ajuste, aprobacion
from .consulta import consultar
from .calendario import armar_semana, detallar_choques, niveles_por_curso
from .forms import GenerarHorarioForm
from .models import Horario
from .motor.generador import generar_propuesta_horario
from .pdf import construir_pdf_horario
from .services import enviar_horario_a_revision_servicio, puede_enviar_a_revision


ROLES_AJUSTE = ROLES_CATALOGO  # Coordinador académico y Administrador, como el envío a revisión.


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
    """Asignaciones del horario marcadas con los choques que bloquean el envío."""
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
        choques = aprobacion.choques_que_bloquean(horario_seleccionado)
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
            "puede_ajustar": tiene_rol(request.user, ROLES_AJUSTE),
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
            "puede_ajustar": tiene_rol(request.user, ROLES_AJUSTE),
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
    horarios = aprobacion.horarios_por_atender(request.user)
    for horario in horarios:
        horario.envio = aprobacion.quien_envio(horario)
    sin_carreras = aprobacion.carreras_del_usuario(request.user) == set()
    return render(request, "horarios/aprobacion_lista.html", {"horarios": horarios, "sin_carreras": sin_carreras})


@login_required
@exige_rol(*aprobacion.ROLES_CONSULTA)
def aprobacion_detalle_view(request, horario_id: int):
    """Detalle de un horario con sus choques y los botones que su rol puede usar."""
    horario = get_object_or_404(Horario.objects.select_related("periodo", "carrera"), pk=horario_id)
    if not aprobacion.puede_ver(request.user, horario):
        raise PermissionDenied(aprobacion.MENSAJE_FUERA_DE_ALCANCE)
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
    if not aprobacion.puede_ver(request.user, horario):
        raise PermissionDenied(aprobacion.MENSAJE_FUERA_DE_ALCANCE)
    ok, mensaje = aprobacion.ejecutar(accion, horario, request.user, request.POST.get("observacion", ""))
    if ok:
        messages.success(request, mensaje)
    elif accion == "rechazar" and "observación es obligatoria" in mensaje:
        request.session["error_observacion"] = mensaje
    else:
        messages.error(request, mensaje)
    return redirect("horarios:aprobacion_detalle", horario.pk)


@login_required
@exige_rol(*ROLES_HORARIO_PUBLICADO)
@require_GET
def mi_horario_view(request):
    """Consulta y descarga del horario publicado con los mismos filtros (HU14)."""
    contexto = consultar(request.user, request.GET)
    if request.GET.get("descargar") == "pdf":
        if contexto.get("sin_ficha"):
            raise PermissionDenied("Tu cuenta de estudiante no tiene carrera y nivel asignados.")
        if contexto["horario"] is None:
            raise Http404("Todavía no hay un horario publicado.")
        horario = contexto["horario"]
        respuesta = FileResponse(
            construir_pdf_horario(contexto),
            as_attachment=True,
            filename=f"Horario-{horario.carrera.codigo}-v{horario.version}.pdf",
            content_type="application/pdf",
        )
        respuesta["Cache-Control"] = "private, no-store"
        return respuesta
    imprimir = request.GET.get("imprimir") == "1" and contexto["horario"] is not None
    plantilla = "horarios/mi_horario_pdf.html" if imprimir else "horarios/mi_horario.html"
    parametros = {
        "carrera": contexto["horario"].carrera_id if contexto["horario"] else "",
        "nivel": contexto.get("nivel") or "",
        "paralelo": contexto.get("paralelo") or "",
        "docente": contexto.get("docente_id") or "",
        "aula": contexto.get("aula_id") or "",
    }
    contexto["enlace_pdf"] = f"{reverse('horarios:mi_horario')}?{urlencode({**parametros, 'descargar': 'pdf'})}"
    return render(request, plantilla, contexto)


def _horario_ajustable(request, horario_id):
    """Horario en Borrador y usuario con permiso para ajustarlo (SIPAD-53)."""
    horario = get_object_or_404(Horario.objects.select_related("periodo", "carrera"), pk=horario_id)
    if not tiene_rol(request.user, ROLES_AJUSTE):
        raise PermissionDenied("Solo Coordinación académica puede ajustar horarios.")
    return horario


def _volver_al_ajuste(horario):
    return redirect("horarios:ajuste", horario.pk)


@login_required
@user_passes_test(es_gestor_horarios)
def ajuste_horario_view(request, horario_id: int):
    """Ajuste manual del horario: movimientos pendientes con revalidación de choques (HU12 / SIPAD-124)."""
    horario = get_object_or_404(Horario.objects.select_related("periodo", "carrera"), pk=horario_id)
    editable = horario.estado == "Borrador" and tiene_rol(request.user, ROLES_AJUSTE)
    pendientes = ajuste.leer_pendientes(request, horario)
    bloques, vigentes = ajuste.cargar_vista(horario, pendientes)
    sin_bloques = not bloques
    total_choques = ajuste.marcar_choques(bloques, vigentes)
    semana = armar_semana(bloques, ajuste.franjas_de_la_jornada(horario) if editable and not sin_bloques else ())
    return render(request, "horarios/ajuste.html", {
        "horario": horario,
        "editable": editable,
        "pendientes": pendientes,
        "sin_bloques": sin_bloques,
        "mensaje_vacio": ajuste.MENSAJE_HORARIO_SIN_BLOQUES,
        "total_choques": total_choques,
        "horas_destino": sorted({f"{fila['inicio']:%H:%M}" for fila in semana["filas_semana"]}),
        **semana,
    })


@login_required
@require_GET
def ajuste_probar_view(request, horario_id: int):
    """Revisa un movimiento sin guardarlo; responde el estado y el mensaje."""
    horario = _horario_ajustable(request, horario_id)
    if horario.estado != "Borrador":
        return JsonResponse({"estado": "error", "mensaje": "Solo se pueden ajustar horarios en Borrador."})
    try:
        bloque_id, dia, inicio = int(request.GET["asignacion"]), int(request.GET["dia"]), ajuste.hora(request.GET["hora"])
    except (KeyError, ValueError):
        return JsonResponse({"estado": "error", "mensaje": "Datos del movimiento no válidos."})
    bloques, vigentes = ajuste.cargar_vista(horario, ajuste.leer_pendientes(request, horario))
    estado, mensaje, _ = ajuste.probar_movimiento(bloques, vigentes, bloque_id, dia, inicio)
    return JsonResponse({"estado": estado, "mensaje": mensaje})


@login_required
@require_POST
def ajuste_mover_view(request, horario_id: int):
    """Deja un movimiento pendiente si no genera choques; si genera, el bloque no se mueve."""
    horario = _horario_ajustable(request, horario_id)
    if horario.estado != "Borrador":
        messages.error(request, f"El horario está {horario.estado}. Solo se pueden ajustar horarios en Borrador.")
        return _volver_al_ajuste(horario)
    try:
        bloque_id, dia, inicio = int(request.POST["asignacion"]), int(request.POST["dia"]), ajuste.hora(request.POST["hora"])
    except (KeyError, ValueError):
        messages.error(request, "Datos del movimiento no válidos.")
        return _volver_al_ajuste(horario)
    pendientes = ajuste.leer_pendientes(request, horario)
    bloques, vigentes = ajuste.cargar_vista(horario, pendientes)
    estado, mensaje, fin = ajuste.probar_movimiento(bloques, vigentes, bloque_id, dia, inicio)
    if estado == "valido":
        bloque = next(b for b in bloques if b.pk == bloque_id)
        ajuste.escribir_pendientes(request, horario, ajuste.registrar_movimiento(pendientes, bloque, dia, inicio, fin))
        messages.success(request, mensaje)
    elif estado == "igual":
        messages.info(request, "El bloque ya está en esa franja.")
    else:
        messages.error(request, mensaje)
    return _volver_al_ajuste(horario)


@login_required
@require_POST
def ajuste_deshacer_view(request, horario_id: int):
    """Revierte el último movimiento pendiente."""
    horario = _horario_ajustable(request, horario_id)
    pendientes = ajuste.leer_pendientes(request, horario)
    if not pendientes:
        messages.info(request, "No hay cambios para deshacer.")
        return _volver_al_ajuste(horario)
    ultimo = pendientes[-1]
    ajuste.escribir_pendientes(request, horario, pendientes[:-1])
    messages.success(
        request,
        f"Se deshizo el último cambio: {ultimo['nombre']} volvió al {ajuste.NOMBRES_DIAS[ultimo['de_dia']]} {ultimo['de_inicio']}.",
    )
    return _volver_al_ajuste(horario)


@login_required
@require_POST
def ajuste_guardar_view(request, horario_id: int):
    """Guarda todos los cambios pendientes, o ninguno si alguno ya no es válido."""
    horario = _horario_ajustable(request, horario_id)
    pendientes = ajuste.leer_pendientes(request, horario)
    if not pendientes:
        messages.info(request, "No hay cambios para guardar.")
        return _volver_al_ajuste(horario)
    try:
        ajuste.guardar_pendientes(horario, pendientes, request.user)
    except ajuste.AjusteRechazado as error:
        if isinstance(error, ajuste.AjusteDesactualizado):
            ajuste.escribir_pendientes(request, horario, [p for p in pendientes if p["id"] != error.bloque_id])
        messages.error(request, f"No se guardó ningún cambio. {error}")
        return _volver_al_ajuste(horario)
    ajuste.escribir_pendientes(request, horario, [])
    messages.success(request, f"Horario guardado: {len(pendientes)} cambio(s) aplicados a la versión {horario.version} en Borrador.")
    return _volver_al_ajuste(horario)
