from datetime import timedelta

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from academico.models import PeriodoAcademico
from auditoria.services import registrar_auditoria

from .forms import DisponibilidadDocenteForm
from .grilla import BLOQUES, DIAS_GRILLA, HORAS_POR_BLOQUE, guardar_grilla, interpretar_celdas, leer_grilla
from .models import DisponibilidadDocente
from .services import (
    obtener_docente_usuario,
    obtener_fecha_limite_periodo,
    periodo_abierto_para_disponibilidad,
    programar_confirmacion_disponibilidad,
)


@login_required
@transaction.atomic
def mi_disponibilidad_index(request):
    guardando = request.method == "POST"
    docente = obtener_docente_usuario(request.user, bloquear=guardando)
    if not docente:
        messages.error(request, "Tu usuario no está asociado a un perfil docente autorizado.")
        return redirect("inicio")

    periodos = PeriodoAcademico.objects.order_by("-fecha_inicio")
    periodo_id = (request.POST if guardando else request.GET).get("periodo", "").strip()

    if periodo_id.isdecimal():
        periodo_actual = periodos.filter(pk=int(periodo_id)).first()
    elif guardando:
        periodo_actual = None
    else:
        periodo_actual = periodos.exclude(estado="Cerrado").first() or periodos.first()

    plazo_abierto = False
    mensaje_plazo = ""
    fecha_limite = None
    error_grilla = ""
    seleccion = None

    if periodo_actual:
        plazo_abierto, mensaje_plazo = periodo_abierto_para_disponibilidad(periodo_actual)
        fecha_limite = obtener_fecha_limite_periodo(periodo_actual)

    if guardando:
        if not periodo_actual or not plazo_abierto:
            messages.error(request, mensaje_plazo or "Elige un período académico válido.")
            return redirect("disponibilidad:index")
        seleccion = interpretar_celdas(request.POST.getlist("celda"))
        if seleccion is None:
            guardado = False
            error_grilla = "La selección contiene franjas no válidas. Revisa los horarios y vuelve a guardar."
        else:
            guardado, error_grilla = guardar_grilla(docente, periodo_actual, seleccion)
        if guardado:
            registrar_auditoria(
                request.user,
                "disponibilidad_docente",
                periodo_actual.pk,
                "MODIFICAR",
                f"Actualizada la grilla de disponibilidad de {docente} en {periodo_actual}",
            )
            programar_confirmacion_disponibilidad(docente, periodo_actual)
            messages.success(request, "Disponibilidad guardada correctamente.")
            return redirect(f"{reverse('disponibilidad:index')}?periodo={periodo_actual.pk}")

    franjas = DisponibilidadDocente.objects.none()
    if periodo_actual:
        franjas = (
            DisponibilidadDocente.objects.filter(docente=docente, periodo=periodo_actual)
            .order_by("dia_semana", "hora_inicio")
        )
    grilla = leer_grilla(franjas)
    marcadas = grilla["marcadas"] if seleccion is None else seleccion
    filas = [
        {
            "etiqueta": f"{inicio:%H:%M} - {fin:%H:%M}",
            "celdas": [
                {
                    "dia": dia,
                    "nombre": nombre,
                    "valor": f"{dia}-{i}",
                    "marcada": (dia, i) in marcadas,
                    "bloqueada": (dia, i) in grilla["bloqueadas"],
                }
                for dia, nombre in DIAS_GRILLA
            ],
        }
        for i, (inicio, fin) in enumerate(BLOQUES)
    ]
    total = timedelta(hours=len(marcadas - grilla["bloqueadas"]) * HORAS_POR_BLOQUE) + grilla["duracion_otras"]

    context = {
        "docente": docente,
        "periodos": periodos,
        "periodo_actual": periodo_actual,
        "dias": DIAS_GRILLA,
        "filas": filas,
        "franjas_otras": grilla["otras"],
        "horas_otras": f"{grilla['duracion_otras'].total_seconds() / 3600:g}",
        "horas_marcadas": f"{total.total_seconds() / 3600:g}",
        "excede": total > timedelta(hours=docente.carga_maxima),
        "horas_por_bloque": HORAS_POR_BLOQUE,
        "error_grilla": error_grilla,
        "plazo_abierto": plazo_abierto,
        "mensaje_plazo": mensaje_plazo,
        "fecha_limite": fecha_limite,
    }
    return render(request, "disponibilidad/index.html", context)


@login_required
@transaction.atomic
def franja_crear(request):
    docente = obtener_docente_usuario(request.user, bloquear=request.method == "POST")
    if not docente:
        messages.error(request, "Tu usuario no está asociado a un perfil docente autorizado.")
        return redirect("inicio")

    initial = {}
    if request.GET.get("periodo", "").isdecimal():
        initial["periodo"] = int(request.GET["periodo"])

    form = DisponibilidadDocenteForm(request.POST if request.method == "POST" else None, initial=initial, docente=docente)
    if request.method == "POST" and form.is_valid():
        franja = form.save(commit=False)
        franja.docente = docente
        franja.save()
        registrar_auditoria(
            request.user,
            "disponibilidad_docente",
            franja.id,
            "CREAR",
            f"Registrada franja {franja.get_dia_semana_display()} {franja.hora_inicio:%H:%M}-{franja.hora_fin:%H:%M}",
        )
        messages.success(request, "Franja de disponibilidad registrada correctamente.")
        return redirect(f"/disponibilidad/?periodo={franja.periodo_id}")

    return render(
        request,
        "disponibilidad/franja_form.html",
        {"form": form, "accion": "Registrar", "docente": docente},
    )


@login_required
@transaction.atomic
def franja_editar(request, pk):
    docente = obtener_docente_usuario(request.user, bloquear=request.method == "POST")
    if not docente:
        messages.error(request, "Tu usuario no está asociado a un perfil docente autorizado.")
        return redirect("inicio")

    franja = get_object_or_404(DisponibilidadDocente, pk=pk, docente=docente)
    abierto, msg_plazo = periodo_abierto_para_disponibilidad(franja.periodo)
    if not abierto:
        messages.error(request, msg_plazo)
        return redirect(f"/disponibilidad/?periodo={franja.periodo_id}")

    form = DisponibilidadDocenteForm(request.POST if request.method == "POST" else None, instance=franja, docente=docente)
    if request.method == "POST" and form.is_valid():
        franja = form.save()
        registrar_auditoria(
            request.user,
            "disponibilidad_docente",
            franja.id,
            "MODIFICAR",
            f"Actualizada franja {franja.get_dia_semana_display()} {franja.hora_inicio:%H:%M}-{franja.hora_fin:%H:%M}",
        )
        messages.success(request, "Franja de disponibilidad actualizada correctamente.")
        return redirect(f"/disponibilidad/?periodo={franja.periodo_id}")

    return render(
        request,
        "disponibilidad/franja_form.html",
        {"form": form, "accion": "Editar", "docente": docente, "objeto": franja},
    )


@login_required
@require_POST
@transaction.atomic
def franja_eliminar(request, pk):
    docente = obtener_docente_usuario(request.user, bloquear=request.method == "POST")
    if not docente:
        messages.error(request, "Tu usuario no está asociado a un perfil docente autorizado.")
        return redirect("inicio")

    franja = get_object_or_404(DisponibilidadDocente, pk=pk, docente=docente)
    periodo_id = franja.periodo_id
    abierto, msg_plazo = periodo_abierto_para_disponibilidad(franja.periodo)
    if not abierto:
        messages.error(request, msg_plazo)
        return redirect(f"/disponibilidad/?periodo={periodo_id}")

    fid = franja.id
    detalle = f"Eliminada franja {franja.get_dia_semana_display()} {franja.hora_inicio:%H:%M}-{franja.hora_fin:%H:%M}"
    franja.delete()
    registrar_auditoria(request.user, "disponibilidad_docente", fid, "ELIMINAR", detalle)
    messages.success(request, "Franja de disponibilidad eliminada correctamente.")
    return redirect(f"/disponibilidad/?periodo={periodo_id}")
