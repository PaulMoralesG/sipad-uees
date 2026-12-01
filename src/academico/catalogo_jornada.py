"""Jornadas y franjas sin solapamiento (SIPAD-79, SIPAD-80)."""
from django.contrib import messages
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse
from django.views.decorators.http import require_POST

from auditoria.services import registrar_auditoria
from seguridad.permisos import ROLES_CATALOGO, exige_rol

from .catalogo_periodo import render_pantalla
from .forms_jornada import FranjaForm, JornadaForm
from .models import Franja, Jornada


def _bloquear_jornadas(*ids):
    """Serializa los cambios simultáneos sobre las franjas de una jornada."""
    claves = sorted({int(i) for i in ids if str(i).isdecimal()})
    list(Jornada.objects.select_for_update().filter(pk__in=claves).order_by("pk"))


def _formulario(request, titulo, form, entidad, detalle, accion):
    if request.method == "POST" and form.is_valid():
        objeto = form.save()
        registrar_auditoria(request.user, entidad, objeto.pk, accion, detalle(objeto))
        messages.success(request, "Registro guardado.")
        return redirect("academico:periodo_lista")
    return render_pantalla(request, ventana={
        "titulo": titulo,
        "form": form,
        "accion": request.path,
        "cerrar_url": reverse("academico:periodo_lista"),
    })


def _detalle_franja(verbo):
    return lambda f: f"{verbo} franja {f.hora_inicio:%H:%M}–{f.hora_fin:%H:%M} de {f.jornada.nombre}"


@exige_rol(*ROLES_CATALOGO)
def jornada_lista(request):
    return redirect("academico:periodo_lista")


@exige_rol(*ROLES_CATALOGO)
@transaction.atomic
def jornada_crear(request):
    form = JornadaForm(request.POST if request.method == "POST" else None)
    return _formulario(
        request, "Nueva jornada", form, "jornada",
        lambda jornada: f"Creada jornada {jornada.nombre}", "CREAR",
    )


@exige_rol(*ROLES_CATALOGO)
@transaction.atomic
def jornada_editar(request, pk):
    jornada = get_object_or_404(Jornada.objects.select_for_update(), pk=pk)
    titulo = f"Editar jornada {jornada.nombre}"
    form = JornadaForm(request.POST if request.method == "POST" else None, instance=jornada)
    return _formulario(
        request, titulo, form, "jornada",
        lambda guardada: f"Actualizada jornada {guardada.nombre}", "MODIFICAR",
    )


@exige_rol(*ROLES_CATALOGO)
@transaction.atomic
def franja_crear(request, jornada_pk=None):
    if jornada_pk is not None:
        get_object_or_404(Jornada, pk=jornada_pk)
    if request.method == "POST":
        datos = request.POST.copy()
        if jornada_pk is not None:
            datos.setdefault("jornada", str(jornada_pk))
        _bloquear_jornadas(datos.get("jornada", ""))
        form = FranjaForm(datos)
    else:
        form = FranjaForm(initial={"jornada": jornada_pk})
    return _formulario(request, "Nueva franja", form, "franja", _detalle_franja("Creada"), "CREAR")


@exige_rol(*ROLES_CATALOGO)
@transaction.atomic
def franja_editar(request, pk):
    franjas = Franja.objects.select_for_update() if request.method == "POST" else Franja.objects
    franja = get_object_or_404(franjas, pk=pk)
    if request.method == "POST":
        _bloquear_jornadas(franja.jornada_id, request.POST.get("jornada", ""))
    form = FranjaForm(request.POST if request.method == "POST" else None, instance=franja)
    return _formulario(request, "Editar franja", form, "franja", _detalle_franja("Actualizada"), "MODIFICAR")


@exige_rol(*ROLES_CATALOGO)
@require_POST
@transaction.atomic
def franja_eliminar(request, pk):
    franja = get_object_or_404(Franja.objects.select_for_update(), pk=pk)
    _bloquear_jornadas(franja.jornada_id)
    franja.delete()
    messages.success(request, "Franja eliminada.")
    return redirect("academico:periodo_lista")
