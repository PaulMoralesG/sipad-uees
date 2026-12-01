"""Formularios para carga de demanda académica (HU09 / SIPAD-31)."""
from django import forms

from academico.models import Campus, Carrera, Curso, Jornada, PeriodoAcademico

from .models import Demanda


class DemandaForm(forms.ModelForm):
    num_paralelos = forms.IntegerField(
        min_value=1,
        label="Número de paralelos",
        widget=forms.NumberInput(attrs={"class": "form-control", "min": 1, "placeholder": "Ej. 2"}),
    )
    cupo = forms.IntegerField(
        min_value=1,
        label="Cupo por paralelo",
        widget=forms.NumberInput(attrs={"class": "form-control", "min": 1, "placeholder": "Ej. 30"}),
    )

    class Meta:
        model = Demanda
        fields = ["periodo", "curso", "carrera", "jornada", "campus", "num_paralelos", "cupo"]
        labels = {
            "periodo": "Período académico",
            "curso": "Curso / Asignatura",
            "carrera": "Carrera",
            "jornada": "Jornada",
            "campus": "Campus",
            "num_paralelos": "Número de paralelos",
            "cupo": "Cupo por paralelo",
        }
        widgets = {
            "periodo": forms.Select(attrs={"class": "form-select"}),
            "curso": forms.Select(attrs={"class": "form-select"}),
            "carrera": forms.Select(attrs={"class": "form-select"}),
            "jornada": forms.Select(attrs={"class": "form-select"}),
            "campus": forms.Select(attrs={"class": "form-select"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            self.fields["cupo"].help_text = (
                "Cambiar este valor actualiza todos los paralelos existentes. "
                "Si lo conservas, cada paralelo mantiene su cupo."
            )
        self.fields["periodo"].queryset = PeriodoAcademico.objects.exclude(estado="Cerrado").order_by("-fecha_inicio")
        if self.instance.pk and self.instance.periodo_id:
            self.fields["periodo"].queryset = PeriodoAcademico.objects.filter(
                pk=self.instance.periodo_id
            ) | self.fields["periodo"].queryset
        self.fields["curso"].queryset = Curso.objects.filter(activo=True).order_by("codigo")
        if self.instance.pk and self.instance.curso_id:
            self.fields["curso"].queryset = Curso.objects.filter(
                pk=self.instance.curso_id
            ) | self.fields["curso"].queryset
        self.fields["carrera"].queryset = Carrera.objects.select_related("facultad").order_by("nombre")
        self.fields["jornada"].queryset = Jornada.objects.order_by("hora_inicio")
        self.fields["campus"].queryset = Campus.objects.order_by("nombre")

    def clean_num_paralelos(self):
        valor = self.cleaned_data.get("num_paralelos")
        if valor is None or valor <= 0:
            raise forms.ValidationError("El número de paralelos debe ser mayor que cero.")
        return valor

    def clean_cupo(self):
        valor = self.cleaned_data.get("cupo")
        if valor is None or valor <= 0:
            raise forms.ValidationError("El cupo por paralelo debe ser mayor que cero.")
        return valor

    def clean(self):
        datos = super().clean()
        periodo = datos.get("periodo")
        curso = datos.get("curso")
        carrera = datos.get("carrera")
        jornada = datos.get("jornada")
        campus = datos.get("campus")

        if all([periodo, curso, carrera, jornada, campus]):
            qs = Demanda.objects.filter(
                periodo=periodo,
                curso=curso,
                carrera=carrera,
                jornada=jornada,
                campus=campus,
            )
            if self.instance.pk:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                raise forms.ValidationError(
                    "Ya existe una demanda registrada para este período, curso, carrera, jornada y campus."
                )
        return datos
