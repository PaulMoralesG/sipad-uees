"""Franjas de una jornada sin solapamiento (SIPAD-79)."""
from django.contrib import messages
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from auditoria.services import registrar_auditoria
from seguridad.permisos import ROLES_CATALOGO, exige_rol

from .forms_jornada import FranjaForm, JornadaForm
from .models import Franja, Jornada


def _formulario(request, titulo, form, destino, entidad, detalle, accion):
    if request.method == "POST" and form.is_valid():
        objeto = form.save()
        registrar_auditoria(request.user, entidad, objeto.pk, accion, detalle(objeto))
        messages.success(request, "Registro guardado.")
        return redirect(destino)
    return render(request, "academico/crud_form.html", {
        "form": form, "titulo": titulo, "cancelar_url": reverse(destino),
    })


@exige_rol(*ROLES_CATALOGO)
def jornada_lista(request):
    return render(request, "academico/jornadas.html", {"jornadas": Jornada.objects.prefetch_related("franjas")})


@exige_rol(*ROLES_CATALOGO)
@transaction.atomic
def jornada_crear(request):
    form = JornadaForm(request.POST if request.method == "POST" else None)
    return _formulario(
        request, "Registrar jornada", form, "academico:jornada_lista", "jornada",
        lambda jornada: f"Creada jornada {jornada.nombre}", "CREAR",
    )


@exige_rol(*ROLES_CATALOGO)
@transaction.atomic
def jornada_editar(request, pk):
    jornada = get_object_or_404(Jornada, pk=pk)
    form = JornadaForm(request.POST if request.method == "POST" else None, instance=jornada)
    return _formulario(
        request, f"Editar jornada {jornada.nombre}", form, "academico:jornada_lista", "jornada",
        lambda guardada: f"Actualizada jornada {guardada.nombre}", "MODIFICAR",
    )


@exige_rol(*ROLES_CATALOGO)
@transaction.atomic
def franja_crear(request, jornada_pk):
    jornada = get_object_or_404(Jornada, pk=jornada_pk)
    form = FranjaForm(request.POST if request.method == "POST" else None, jornada=jornada)
    return _formulario(
        request, f"Nueva franja de {jornada.nombre}", form, "academico:jornada_lista", "franja",
        lambda franja: f"Creada franja {franja.hora_inicio:%H:%M}–{franja.hora_fin:%H:%M}", "CREAR",
    )


@exige_rol(*ROLES_CATALOGO)
@require_POST
@transaction.atomic
def franja_eliminar(request, pk):
    franja = get_object_or_404(Franja, pk=pk)
    franja.delete()
    messages.success(request, "Franja eliminada.")
    return redirect("academico:jornada_lista")
