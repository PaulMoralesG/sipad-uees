"""Vistas del módulo de horarios (HU10 / SIPAD-32)."""
from urllib.parse import urlencode

from seguridad.permisos import ROLES_REGLAS_LECTURA, tiene_rol

from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from .forms import GenerarHorarioForm
from .models import Horario
from .motor.generador import generar_propuesta_horario


def es_gestor_horarios(user):
    """Permite generar horarios a Coordinador académico, Director de carrera o Administrador."""
    if not user.is_authenticated:
        return False
    if user.is_superuser:
        return True
    return user.groups.filter(
        name__in=["Coordinador académico", "Director de carrera", "Administrador"]
    ).exists()


@login_required
@user_passes_test(es_gestor_horarios)
def generar_propuesta_view(request):
    """Pantalla para generar y consultar propuestas de horario en estado Borrador (HU10)."""
    horario_seleccionado = None

    horario_id = request.GET.get("horario_id", "").strip()
    if horario_id.isdecimal():
        horario_seleccionado = get_object_or_404(
            Horario.objects.select_related("periodo", "carrera"),
            pk=int(horario_id),
        )

    if request.method == "POST":
        form = GenerarHorarioForm(request.POST)
        if form.is_valid():
            resultado = generar_propuesta_horario(
                periodo=form.cleaned_data["periodo"],
                carrera=form.cleaned_data["carrera"],
                usuario=request.user,
                observacion=form.cleaned_data["observacion"],
            )
            messages.success(
                request,
                f"Propuesta generada en estado {resultado.horario.estado} "
                f"(v{resultado.horario.version}): {resultado.paralelos_asignados} de "
                f"{resultado.total_paralelos} paralelos asignados ({resultado.porcentaje_asignacion:.2f}%).",
            )
            consulta = urlencode({"horario_id": resultado.horario.pk})
            return redirect(f"{reverse('horarios:index')}?{consulta}")
    else:
        initial = {}
        if horario_seleccionado:
            initial = {
                "periodo": horario_seleccionado.periodo_id,
                "carrera": horario_seleccionado.carrera_id,
            }
        form = GenerarHorarioForm(initial=initial)

    asignaciones = []
    if horario_seleccionado:
        asignaciones = list(
            horario_seleccionado.asignaciones.select_related(
                "paralelo__demanda__curso",
                "docente",
                "recurso",
            ).order_by("dia_semana", "hora_inicio", "paralelo__demanda__curso__codigo", "paralelo__codigo")
        )

    versiones_recientes = Horario.objects.select_related("periodo", "carrera").order_by("-id")[:15]

    return render(
        request,
        "horarios/generar.html",
        {
            "form": form,
            "puede_consultar_reglas": tiene_rol(request.user, ROLES_REGLAS_LECTURA),
            "resultado": horario_seleccionado.resultado_generacion if horario_seleccionado else None,
            "horario": horario_seleccionado,
            "asignaciones": asignaciones,
            "versiones_recientes": versiones_recientes,
        },
    )
