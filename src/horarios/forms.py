"""Formularios del módulo de horarios (HU10 / SIPAD-32)."""
from django import forms

from academico.models import Carrera, PeriodoAcademico


class GenerarHorarioForm(forms.Form):
    periodo = forms.ModelChoiceField(
        queryset=PeriodoAcademico.objects.exclude(estado="Cerrado").order_by("-fecha_inicio"),
        label="Período académico",
    )
    carrera = forms.ModelChoiceField(
        queryset=Carrera.objects.select_related("facultad").order_by("nombre"),
        label="Carrera",
    )
    observacion = forms.CharField(
        label="Observación (opcional)",
        required=False,
        widget=forms.TextInput(attrs={"placeholder": "Ej. Primera corrida con demanda confirmada"}),
    )
