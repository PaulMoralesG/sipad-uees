"""Campus y cursos habilitados de un docente (SIPAD-83)."""
from django.contrib import messages
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render

from auditoria.services import registrar_auditoria
from seguridad.permisos import ROLES_CATALOGO, exige_rol

from .models import Campus, Curso, Docente, DocenteCurso


@exige_rol(*ROLES_CATALOGO)
@transaction.atomic
def docente_campus(request, pk):
    docente = get_object_or_404(Docente.objects.prefetch_related("campus", "cursos"), pk=pk)
    if request.method == "POST":
        docente.campus.set(Campus.objects.filter(pk__in=request.POST.getlist("campus")))
        cursos = list(Curso.objects.filter(pk__in=request.POST.getlist("cursos")))
        ids = {curso.pk for curso in cursos}
        actuales = {vinculo.curso_id: vinculo for vinculo in docente.docentecurso_set.all()}
        for curso in cursos:
            if curso.pk not in actuales:
                DocenteCurso.objects.create(docente=docente, curso=curso, prioridad=1)
        for curso_id, vinculo in actuales.items():
            if curso_id not in ids:
                vinculo.delete()
        registrar_auditoria(
            request.user, "docente", docente.pk, "MODIFICAR",
            f"Campus y cursos de {docente.cedula}",
        )
        messages.success(request, "Campus y cursos guardados.")
        return redirect("academico:docente_campus", pk=docente.pk)
    return render(request, "academico/docente_campus.html", {
        "docente": docente,
        "campus": Campus.objects.order_by("nombre"),
        "cursos": Curso.objects.order_by("codigo"),
        "campus_ids": set(docente.campus.values_list("pk", flat=True)),
        "curso_ids": set(docente.cursos.values_list("pk", flat=True)),
    })
