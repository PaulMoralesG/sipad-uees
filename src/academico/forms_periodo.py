from django import forms

from .forms import CodigoUnicoForm
from .models import PeriodoAcademico


class PeriodoAcademicoForm(CodigoUnicoForm):
    class Meta:
        model = PeriodoAcademico
        fields = ["codigo", "fecha_inicio", "fecha_fin", "fecha_limite_disponibilidad", "estado"]
        labels = {
            "codigo": "Nombre",
            "fecha_inicio": "Fecha inicio",
            "fecha_fin": "Fecha fin",
            "fecha_limite_disponibilidad": "Límite de disponibilidad",
        }
        widgets = {
            "fecha_inicio": forms.DateInput(format="%Y-%m-%d", attrs={"type": "date"}),
            "fecha_fin": forms.DateInput(format="%Y-%m-%d", attrs={"type": "date"}),
            "fecha_limite_disponibilidad": forms.DateInput(format="%Y-%m-%d", attrs={"type": "date"}),
            "estado": forms.Select(),
        }
