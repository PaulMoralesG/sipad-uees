from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from academico.models import PeriodoAcademico
from .forms import DisponibilidadDocenteForm
from .models import DisponibilidadDocente
from .services import (
    obtener_docente_usuario,
    obtener_fecha_limite_periodo,
    periodo_abierto_para_disponibilidad,
    registrar_auditoria,
)


@login_required
def mi_disponibilidad_index(request):
    docente = obtener_docente_usuario(request.user)
    if not docente:
        messages.error(request, "Tu usuario no está asociado a un perfil de docente activo.")
        return redirect("inicio")

    periodos = PeriodoAcademico.objects.order_by("-activo", "-fecha_inicio")
    periodo_id = request.GET.get("periodo", "").strip()

    if periodo_id.isdigit():
        periodo_actual = periodos.filter(pk=int(periodo_id)).first()
    else:
        periodo_actual = periodos.filter(activo=True).first() or periodos.first()

    franjas = DisponibilidadDocente.objects.none()
    plazo_abierto = False
    mensaje_plazo = ""
    fecha_limite = None

    if periodo_actual:
        franjas = (
            DisponibilidadDocente.objects.filter(docente=docente, periodo=periodo_actual)
            .order_by("dia_semana", "hora_inicio")
        )
        plazo_abierto, mensaje_plazo = periodo_abierto_para_disponibilidad(periodo_actual)
        fecha_limite = obtener_fecha_limite_periodo(periodo_actual)

    context = {
        "docente": docente,
        "periodos": periodos,
        "periodo_actual": periodo_actual,
        "franjas": franjas,
        "plazo_abierto": plazo_abierto,
        "mensaje_plazo": mensaje_plazo,
        "fecha_limite": fecha_limite,
    }
    return render(request, "disponibilidad/index.html", context)


@login_required
def franja_crear(request):
    docente = obtener_docente_usuario(request.user)
    if not docente:
        messages.error(request, "Tu usuario no está asociado a un perfil de docente activo.")
        return redirect("inicio")

    initial = {}
    if request.GET.get("periodo", "").isdigit():
        initial["periodo"] = int(request.GET["periodo"])

    form = DisponibilidadDocenteForm(request.POST or None, initial=initial, docente=docente)
    if request.method == "POST" and form.is_valid():
        franja = form.save(commit=False)
        franja.docente = docente
        franja.save()
        registrar_auditoria(
            request.user,
            "disponibilidad_docente",
            franja.id,
            "INSERT",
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
def franja_editar(request, pk):
    docente = obtener_docente_usuario(request.user)
    if not docente:
        messages.error(request, "Tu usuario no está asociado a un perfil de docente activo.")
        return redirect("inicio")

    franja = get_object_or_404(DisponibilidadDocente, pk=pk, docente=docente)
    abierto, msg_plazo = periodo_abierto_para_disponibilidad(franja.periodo)
    if not abierto:
        messages.error(request, msg_plazo)
        return redirect(f"/disponibilidad/?periodo={franja.periodo_id}")

    form = DisponibilidadDocenteForm(request.POST or None, instance=franja, docente=docente)
    if request.method == "POST" and form.is_valid():
        franja = form.save()
        registrar_auditoria(
            request.user,
            "disponibilidad_docente",
            franja.id,
            "UPDATE",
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
def franja_eliminar(request, pk):
    docente = obtener_docente_usuario(request.user)
    if not docente:
        messages.error(request, "Tu usuario no está asociado a un perfil de docente activo.")
        return redirect("inicio")

    if request.method == "POST":
        franja = get_object_or_404(DisponibilidadDocente, pk=pk, docente=docente)
        periodo_id = franja.periodo_id
        abierto, msg_plazo = periodo_abierto_para_disponibilidad(franja.periodo)
        if not abierto:
            messages.error(request, msg_plazo)
            return redirect(f"/disponibilidad/?periodo={periodo_id}")

        fid = franja.id
        detalle = f"Eliminada franja {franja.get_dia_semana_display()} {franja.hora_inicio:%H:%M}-{franja.hora_fin:%H:%M}"
        franja.delete()
        registrar_auditoria(request.user, "disponibilidad_docente", fid, "DELETE", detalle)
        messages.success(request, "Franja de disponibilidad eliminada correctamente.")
        return redirect(f"/disponibilidad/?periodo={periodo_id}")

    return redirect("disponibilidad:index")