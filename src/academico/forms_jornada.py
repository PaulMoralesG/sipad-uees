from django import forms

from .models import Franja, Jornada


class JornadaForm(forms.ModelForm):
    class Meta:
        model = Jornada
        fields = ["nombre", "hora_inicio", "hora_fin"]
        widgets = {
            "hora_inicio": forms.TimeInput(attrs={"type": "time"}),
            "hora_fin": forms.TimeInput(attrs={"type": "time"}),
        }


class FranjaForm(forms.ModelForm):
    class Meta:
        model = Franja
        fields = ["hora_inicio", "hora_fin"]
        widgets = {
            "hora_inicio": forms.TimeInput(attrs={"type": "time"}),
            "hora_fin": forms.TimeInput(attrs={"type": "time"}),
        }

    def __init__(self, *args, jornada=None, **kwargs):
        super().__init__(*args, **kwargs)
        if jornada is not None:
            self.instance.jornada = jornada
