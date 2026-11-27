"""Formularios del módulo de horarios (HU10 / SIPAD-32 y HU16 / RF17)."""
from django import forms
from django.core.exceptions import ValidationError

from academico.models import Carrera, PeriodoAcademico

from .models import ReglaAsignacion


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


class ReglaAsignacionForm(forms.ModelForm):
    """Formulario para parametrizar reglas y prioridades del generador sin modificar código (HU16 / RF17)."""

    class Meta:
        model = ReglaAsignacion
        fields = [
            "codigo",
            "nombre",
            "tipo",
            "periodo",
            "carrera",
            "tipo_valor",
            "valor",
            "unidad",
            "descripcion",
            "activa",
        ]
        widgets = {
            "codigo": forms.TextInput(attrs={"placeholder": "Ej. MAX_HORAS_CONTINUAS"}),
            "nombre": forms.TextInput(attrs={"placeholder": "Ej. Máximo de horas continuas por docente"}),
            "valor": forms.TextInput(attrs={"placeholder": 'Ej. 4, true, o ["LUNES","MARTES"]'}),
            "unidad": forms.TextInput(attrs={"placeholder": "Ej. horas académicas, minutos"}),
            "descripcion": forms.Textarea(attrs={"rows": 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["periodo"].required = False
        self.fields["periodo"].empty_label = "Todos los períodos (General)"
        self.fields["carrera"].required = False
        self.fields["carrera"].empty_label = "Todas las carreras (General)"

    def clean_codigo(self):
        return self.cleaned_data["codigo"].strip().upper()

    def clean(self):
        cleaned = super().clean()
        codigo = cleaned.get("codigo")
        tipo_valor = cleaned.get("tipo_valor")
        valor = cleaned.get("valor")
        periodo = cleaned.get("periodo")
        carrera = cleaned.get("carrera")

        if codigo in ("MAX_HORAS_CONTINUAS", "DURACION_HORA_ACADEMICA") and tipo_valor == "ENTERO" and valor is not None:
            try:
                if int(valor) <= 0:
                    self.add_error("valor", "El valor debe ser un entero mayor que 0.")
            except ValueError:
                pass

        if codigo == "PAUSA_MINIMA" and tipo_valor == "ENTERO" and valor is not None:
            try:
                if int(valor) < 0:
                    self.add_error("valor", "La pausa mínima no puede ser negativa.")
            except ValueError:
                pass

        if codigo:
            qs = ReglaAsignacion.objects.filter(codigo=codigo, periodo=periodo, carrera=carrera)
            if self.instance and self.instance.pk:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                raise ValidationError(
                    "Ya existe una regla con ese código para el mismo alcance de período y carrera."
                )

        return cleaned
