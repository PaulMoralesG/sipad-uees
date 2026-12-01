"""Docentes: cédula única, campus, cursos habilitados y valor hora (SIPAD-82, SIPAD-84)."""
from django.contrib import messages
from django.db import transaction
from django.db.models import Prefetch, ProtectedError, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.http import urlencode
from django.views.decorators.http import require_POST

from auditoria.services import registrar_auditoria
from seguridad.permisos import ROLES_CATALOGO, exige_rol

from .forms_docente import DocenteForm
from .models import Docente, DocenteValorHora


def _contexto_lista(request):
    q = request.GET.get("q", "").strip()
    valores = DocenteValorHora.objects.select_related("periodo").order_by("-periodo__fecha_inicio")
    docentes = Docente.objects.select_related("departamento").prefetch_related(
        "campus", "cursos", Prefetch("valores_hora", queryset=valores),
    )
    if q:
        docentes = docentes.filter(Q(cedula__icontains=q) | Q(nombres__icontains=q))
    return {"docentes": docentes, "q": q, "sufijo_filtros": f"?{urlencode({'q': q})}" if q else ""}


def render_lista(request, ventana=None):
    contexto = _contexto_lista(request)
    contexto["ventana"] = ventana
    return render(request, "academico/docentes/lista.html", contexto)


def _formulario(request, titulo, form, mensaje, detalle, accion):
    volver = reverse("academico:docente_lista") + _contexto_lista(request)["sufijo_filtros"]
    if request.method == "POST" and form.is_valid():
        docente = form.save()
        registrar_auditoria(request.user, "docente", docente.pk, accion, detalle(docente))
        messages.success(request, mensaje)
        return redirect(volver)
    return render_lista(request, ventana={
        "titulo": titulo,
        "form": form,
        "accion": request.get_full_path(),
        "cerrar_url": volver,
    })


@exige_rol(*ROLES_CATALOGO)
def docente_lista(request):
    return render_lista(request)


@exige_rol(*ROLES_CATALOGO)
@transaction.atomic
def docente_crear(request):
    form = DocenteForm(request.POST if request.method == "POST" else None)
    return _formulario(
        request, "Registrar docente", form, "Docente registrado correctamente.",
        lambda d: f"Creado docente {d.cedula}", "CREAR",
    )


@exige_rol(*ROLES_CATALOGO)
@transaction.atomic
def docente_editar(request, pk):
    docentes = Docente.objects.select_for_update() if request.method == "POST" else Docente.objects
    docente = get_object_or_404(docentes, pk=pk)
    titulo = f"Editar docente {docente.nombres}"
    form = DocenteForm(request.POST if request.method == "POST" else None, instance=docente)
    return _formulario(
        request, titulo, form, "Docente actualizado correctamente.",
        lambda d: f"Actualizado docente {d.cedula}", "MODIFICAR",
    )


@exige_rol(*ROLES_CATALOGO)
@require_POST
@transaction.atomic
def docente_eliminar(request, pk):
    docente = get_object_or_404(Docente, pk=pk)
    try:
        docente.delete()
    except ProtectedError:
        messages.error(request, "No se puede eliminar el docente porque tiene registros asociados.")
        return redirect("academico:docente_lista")
    messages.success(request, "Docente eliminado.")
    return redirect("academico:docente_lista")
