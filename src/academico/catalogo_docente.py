"""CRUD de docentes con cédula única y valor hora (SIPAD-82)."""
from django.contrib import messages
from django.db import transaction
from django.db.models import ProtectedError
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from auditoria.services import registrar_auditoria
from seguridad.permisos import ROLES_CATALOGO, exige_rol

from .forms_docente import DocenteForm
from .models import Docente


def _formulario(request, titulo, form, entidad, detalle, accion):
    if request.method == "POST" and form.is_valid():
        objeto = form.save()
        registrar_auditoria(request.user, entidad, objeto.pk, accion, detalle(objeto))
        messages.success(request, "Registro guardado.")
        return redirect("academico:docente_lista")
    return render(request, "academico/crud_form.html", {
        "form": form, "titulo": titulo, "cancelar_url": reverse("academico:docente_lista"),
    })


@exige_rol(*ROLES_CATALOGO)
def docente_lista(request):
    filas = []
    for docente in Docente.objects.select_related("departamento").prefetch_related("valores_hora"):
        valor = docente.valores_hora.order_by("-periodo__fecha_inicio").first()
        filas.append({
            "valores": [
                docente.cedula, docente.nombres,
                f"{valor.valor_hora} ({valor.periodo.codigo})" if valor else "—",
            ],
            "editar_url": reverse("academico:docente_editar", args=[docente.pk]),
            "eliminar_url": reverse("academico:docente_eliminar", args=[docente.pk]),
        })
    return render(request, "academico/crud_lista.html", {
        "titulo": "Docentes",
        "encabezados": ["Cédula", "Nombre", "Valor hora"],
        "filas": filas,
        "nuevo_url": reverse("academico:docente_crear"),
        "nuevo_label": "Nuevo docente",
        "vacio": "Todavía no hay docentes.",
    })


@exige_rol(*ROLES_CATALOGO)
@transaction.atomic
def docente_crear(request):
    form = DocenteForm(request.POST if request.method == "POST" else None)
    return _formulario(request, "Registrar docente", form, "docente", lambda d: f"Creado docente {d.cedula}", "CREAR")


@exige_rol(*ROLES_CATALOGO)
@transaction.atomic
def docente_editar(request, pk):
    docente = get_object_or_404(Docente, pk=pk)
    form = DocenteForm(request.POST if request.method == "POST" else None, instance=docente)
    return _formulario(request, f"Editar docente {docente.nombres}", form, "docente", lambda d: f"Actualizado docente {d.cedula}", "MODIFICAR")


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
