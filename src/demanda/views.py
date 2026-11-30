"""Vistas para carga y gestión de demanda académica (HU09 / SIPAD-31)."""
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Q, Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from academico.models import Campus, Carrera, Jornada, PeriodoAcademico

from .forms import DemandaForm
from .models import Demanda
from .services import (
    actualizar_demanda_con_paralelos,
    eliminar_demanda,
    registrar_demanda_con_paralelos,
)


def es_gestor_demanda(user):
    """Permite gestionar demanda a Coordinador académico, Director de carrera o Administrador."""
    if not user.is_authenticated:
        return False
    if user.is_superuser:
        return True
    return user.groups.filter(
        name__in=["Coordinador académico", "Director de carrera", "Administrador"]
    ).exists()


def _aplicar_errores_validacion(form, error: ValidationError):
    if hasattr(error, "message_dict"):
        for campo, mensajes in error.message_dict.items():
            destino = None if campo == "__all__" else campo
            for mensaje in mensajes:
                form.add_error(destino, mensaje)
    else:
        for mensaje in error.messages:
            form.add_error(None, mensaje)


@login_required
@user_passes_test(es_gestor_demanda)
def demanda_index(request):
    """Lista la demanda académica filtrada y muestra los paralelos generados."""
    periodos = PeriodoAcademico.objects.order_by("-fecha_inicio")
    periodo_id = request.GET.get("periodo", "").strip()
    carrera_id = request.GET.get("carrera", "").strip()
    jornada_id = request.GET.get("jornada", "").strip()
    campus_id = request.GET.get("campus", "").strip()
    q = request.GET.get("q", "").strip()

    demandas_qs = (
        Demanda.objects.select_related("periodo", "curso", "carrera", "jornada", "campus")
        .prefetch_related("paralelos")
        .order_by("-periodo__fecha_inicio", "carrera__codigo", "curso__codigo")
    )

    if periodo_id.isdecimal():
        demandas_qs = demandas_qs.filter(periodo_id=int(periodo_id))
    if carrera_id.isdecimal():
        demandas_qs = demandas_qs.filter(carrera_id=int(carrera_id))
    if jornada_id.isdecimal():
        demandas_qs = demandas_qs.filter(jornada_id=int(jornada_id))
    if campus_id.isdecimal():
        demandas_qs = demandas_qs.filter(campus_id=int(campus_id))
    if q:
        demandas_qs = demandas_qs.filter(
            Q(curso__codigo__icontains=q)
            | Q(curso__nombre__icontains=q)
            | Q(carrera__codigo__icontains=q)
            | Q(carrera__nombre__icontains=q)
        )

    totales = demandas_qs.aggregate(
        total_paralelos=Sum("num_paralelos"),
    )
    total_cupos = sum(d.num_paralelos * d.cupo for d in demandas_qs)

    context = {
        "demandas": demandas_qs,
        "periodos": periodos,
        "carreras": Carrera.objects.order_by("nombre"),
        "jornadas": Jornada.objects.order_by("hora_inicio"),
        "campus_list": Campus.objects.order_by("nombre"),
        "periodo_id": periodo_id,
        "carrera_id": carrera_id,
        "jornada_id": jornada_id,
        "campus_id": campus_id,
        "q": q,
        "total_paralelos": totales["total_paralelos"] or 0,
        "total_cupos": total_cupos,
    }
    return render(request, "demanda/index.html", context)


@login_required
@user_passes_test(es_gestor_demanda)
@transaction.atomic
def demanda_crear(request):
    """Registra una nueva demanda académica y genera sus paralelos."""
    initial = {}
    if request.GET.get("periodo", "").isdecimal():
        initial["periodo"] = int(request.GET["periodo"])

    form = DemandaForm(request.POST if request.method == "POST" else None, initial=initial)
    if request.method == "POST" and form.is_valid():
        try:
            demanda = registrar_demanda_con_paralelos(
                periodo=form.cleaned_data["periodo"],
                curso=form.cleaned_data["curso"],
                carrera=form.cleaned_data["carrera"],
                jornada=form.cleaned_data["jornada"],
                campus=form.cleaned_data["campus"],
                num_paralelos=form.cleaned_data["num_paralelos"],
                cupo=form.cleaned_data["cupo"],
                usuario=request.user,
            )
            messages.success(
                request,
                f"Demanda registrada para {demanda.curso} con {demanda.num_paralelos} paralelo(s) generado(s).",
            )
            return redirect(f"/demanda/?periodo={demanda.periodo_id}")
        except ValidationError as error:
            _aplicar_errores_validacion(form, error)

    return render(request, "demanda/demanda_form.html", {"form": form, "accion": "Registrar"})


@login_required
@user_passes_test(es_gestor_demanda)
@transaction.atomic
def demanda_editar(request, pk):
    """Actualiza una demanda existente y sincroniza sus paralelos."""
    queryset = Demanda.objects.select_for_update() if request.method == "POST" else Demanda.objects.all()
    demanda = get_object_or_404(queryset, pk=pk)
    form = DemandaForm(request.POST if request.method == "POST" else None, instance=demanda)
    if request.method == "POST" and form.is_valid():
        try:
            demanda = actualizar_demanda_con_paralelos(
                demanda,
                periodo=form.cleaned_data["periodo"],
                curso=form.cleaned_data["curso"],
                carrera=form.cleaned_data["carrera"],
                jornada=form.cleaned_data["jornada"],
                campus=form.cleaned_data["campus"],
                num_paralelos=form.cleaned_data["num_paralelos"],
                cupo=form.cleaned_data["cupo"],
                usuario=request.user,
            )
            messages.success(
                request,
                f"Demanda actualizada ({demanda.num_paralelos} paralelo(s) de cupo {demanda.cupo}).",
            )
            return redirect(f"/demanda/?periodo={demanda.periodo_id}")
        except ValidationError as error:
            _aplicar_errores_validacion(form, error)

    return render(
        request,
        "demanda/demanda_form.html",
        {"form": form, "accion": "Editar", "objeto": demanda},
    )


@login_required
@user_passes_test(es_gestor_demanda)
@require_POST
@transaction.atomic
def demanda_eliminar(request, pk):
    """Elimina una demanda y sus paralelos."""
    demanda = get_object_or_404(Demanda.objects.select_for_update(), pk=pk)
    periodo_id = demanda.periodo_id
    ok, mensaje = eliminar_demanda(demanda, request.user)
    (messages.success if ok else messages.error)(request, mensaje)
    return redirect(f"/demanda/?periodo={periodo_id}")
