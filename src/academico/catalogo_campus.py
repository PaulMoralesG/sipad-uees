"""Campus y cursos habilitados de un docente (SIPAD-83).

La pantalla es el formulario del docente (SIPAD-84); esta ruta abre ese
formulario y admite actualizar solo las asignaciones.
"""
from django.contrib import messages
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect

from auditoria.services import registrar_auditoria
from seguridad.permisos import ROLES_CATALOGO, exige_rol

from .forms_docente import AsignacionesForm, guardar_asignaciones
from .models import Docente


@exige_rol(*ROLES_CATALOGO)
@transaction.atomic
def docente_campus(request, pk):
    docente = get_object_or_404(Docente.objects.select_for_update(), pk=pk)
    if request.method == "POST":
        form = AsignacionesForm(request.POST)
        if form.is_valid():
            guardar_asignaciones(docente, form.cleaned_data["campus"], form.cleaned_data["cursos"])
            registrar_auditoria(
                request.user, "docente", docente.pk, "MODIFICAR",
                f"Campus y cursos de {docente.cedula}",
            )
            messages.success(request, "Campus y cursos guardados.")
        else:
            for errores in form.errors.values():
                messages.error(request, " ".join(errores))
    return redirect("academico:docente_editar", pk=docente.pk)
