"""Período académico: la fecha de inicio debe ser anterior a la de fin (SIPAD-78)."""
from django.contrib import messages
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from auditoria.services import registrar_auditoria
from seguridad.permisos import ROLES_CATALOGO, exige_rol

from .forms_periodo import PeriodoAcademicoForm
from .models import PeriodoAcademico


def _formulario(request, titulo, form, entidad, detalle, accion):
    if request.method == "POST" and form.is_valid():
        objeto = form.save()
        registrar_auditoria(request.user, entidad, objeto.pk, accion, detalle(objeto))
        messages.success(request, "Registro guardado.")
        return redirect("academico:periodo_lista")
    return render(request, "academico/crud_form.html", {
        "form": form, "titulo": titulo, "cancelar_url": reverse("academico:periodo_lista"),
    })


@exige_rol(*ROLES_CATALOGO)
def periodo_lista(request):
    filas = [{
        "valores": [p.codigo, f"{p.fecha_inicio:%d/%m/%Y}", f"{p.fecha_fin:%d/%m/%Y}", p.estado],
        "editar_url": reverse("academico:periodo_editar", args=[p.pk]),
    } for p in PeriodoAcademico.objects.all()]
    return render(request, "academico/crud_lista.html", {
        "titulo": "Períodos académicos",
        "encabezados": ["Código", "Inicio", "Fin", "Estado"],
        "filas": filas,
        "nuevo_url": reverse("academico:periodo_crear"),
        "nuevo_label": "Nuevo período",
        "vacio": "Todavía no hay períodos.",
    })


@exige_rol(*ROLES_CATALOGO)
@transaction.atomic
def periodo_crear(request):
    form = PeriodoAcademicoForm(request.POST if request.method == "POST" else None)
    return _formulario(request, "Registrar período", form, "periodo_academico", lambda p: f"Creado período {p.codigo}", "CREAR")


@exige_rol(*ROLES_CATALOGO)
@transaction.atomic
def periodo_editar(request, pk):
    periodo = get_object_or_404(PeriodoAcademico, pk=pk)
    form = PeriodoAcademicoForm(request.POST if request.method == "POST" else None, instance=periodo)
    return _formulario(request, f"Editar período {periodo.codigo}", form, "periodo_academico", lambda p: f"Actualizado período {p.codigo}", "MODIFICAR")
