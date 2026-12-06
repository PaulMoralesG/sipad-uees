"""Pantalla de período y jornadas (SIPAD-78, SIPAD-80)."""
from django.contrib import messages
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from auditoria.services import registrar_auditoria
from seguridad.permisos import ROLES_CATALOGO, exige_rol

from .forms_periodo import PeriodoAcademicoForm
from .models import Jornada, PeriodoAcademico


def render_pantalla(request, periodo_form=None, editando=False, ventana=None):
    """Período académico arriba y, debajo, jornadas con sus franjas.

    Sin ``periodo_form`` se muestra el período más reciente. ``ventana`` abre el
    formulario de jornada o franja sobre la pantalla.
    """
    periodos = list(PeriodoAcademico.objects.all())
    if periodo_form is None:
        periodo_form = PeriodoAcademicoForm(instance=periodos[0] if periodos else None)
    pk = periodo_form.instance.pk
    # Los datos guardados, aunque el formulario traiga valores rechazados.
    guardado = next((p for p in periodos if p.pk == pk), None)
    return render(request, "academico/periodo/index.html", {
        "periodos": periodos,
        "periodo": guardado,
        "periodo_form": periodo_form,
        "periodo_action": (
            reverse("academico:periodo_editar", args=[guardado.pk]) if guardado
            else reverse("academico:periodo_crear")
        ),
        "editando": editando,
        "jornadas": list(Jornada.objects.prefetch_related("franjas").order_by("hora_inicio", "nombre")),
        "ventana": ventana,
    })


def _guardar(request, periodo, accion, detalle):
    form = PeriodoAcademicoForm(request.POST if request.method == "POST" else None, instance=periodo)
    if request.method == "POST" and form.is_valid():
        objeto = form.save()
        registrar_auditoria(request.user, "periodo_academico", objeto.pk, accion, detalle(objeto))
        messages.success(request, "Registro guardado.")
        return redirect("academico:periodo_editar", objeto.pk)
    return render_pantalla(request, periodo_form=form, editando=True)


@exige_rol(*ROLES_CATALOGO)
def periodo_lista(request):
    elegido = request.GET.get("periodo", "")
    if elegido.isdecimal():
        return redirect("academico:periodo_editar", int(elegido))
    return render_pantalla(request)


@exige_rol(*ROLES_CATALOGO)
@transaction.atomic
def periodo_crear(request):
    return _guardar(request, None, "CREAR", lambda p: f"Creado período {p.codigo}")


@exige_rol(*ROLES_CATALOGO)
@transaction.atomic
def periodo_editar(request, pk):
    periodo = get_object_or_404(PeriodoAcademico, pk=pk)
    return _guardar(request, periodo, "MODIFICAR", lambda p: f"Actualizado período {p.codigo}")
