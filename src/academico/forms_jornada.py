from django import forms

from .models import Franja, Jornada


def _hora():
    return forms.TimeInput(format="%H:%M", attrs={"type": "time"})


class JornadaForm(forms.ModelForm):
    class Meta:
        model = Jornada
        fields = ["nombre", "hora_inicio", "hora_fin"]
        labels = {"hora_inicio": "Hora inicio", "hora_fin": "Hora fin"}
        widgets = {"hora_inicio": _hora(), "hora_fin": _hora()}


class FranjaForm(forms.ModelForm):
    class Meta:
        model = Franja
        fields = ["jornada", "hora_inicio", "hora_fin"]
        labels = {"hora_inicio": "Hora inicio", "hora_fin": "Hora fin"}
        widgets = {"hora_inicio": _hora(), "hora_fin": _hora()}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["jornada"].queryset = Jornada.objects.order_by("hora_inicio", "nombre")
        self.fields["jornada"].empty_label = "Selecciona..."
