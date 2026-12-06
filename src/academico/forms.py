from django import forms
from django.forms import inlineformset_factory

from .models import Campus, Carrera, Curso, Facultad, PlanEstudio, PlanEstudioCurso


class CodigoUnicoForm(forms.ModelForm):
    def clean_codigo(self):
        codigo = self.cleaned_data["codigo"].strip().upper()
        modelo = self._meta.model
        registrados = modelo.objects.filter(codigo__iexact=codigo).exclude(pk=self.instance.pk)
        if registrados.exists():
            raise forms.ValidationError(f"Ya existe un registro con el código '{codigo}'.")
        return codigo


class CampusForm(CodigoUnicoForm):
    class Meta:
        model = Campus
        fields = ["institucion", "codigo", "nombre", "ciudad"]
        labels = {"institucion": "Institución", "codigo": "Código"}
        widgets = {"institucion": forms.Select(attrs={"class": "form-select"})}


class FacultadForm(CodigoUnicoForm):
    class Meta:
        model = Facultad
        fields = ["institucion", "codigo", "nombre"]
        labels = {"institucion": "Institución", "codigo": "Código"}
        widgets = {"institucion": forms.Select(attrs={"class": "form-select"})}


class CarreraForm(CodigoUnicoForm):
    class Meta:
        model = Carrera
        fields = ["facultad", "codigo", "nombre", "modalidad"]
        labels = {"codigo": "Código"}
        widgets = {
            "facultad": forms.Select(attrs={"class": "form-select"}),
            "modalidad": forms.Select(attrs={"class": "form-select"}),
        }


class PlanEstudioForm(CodigoUnicoForm):
    class Meta:
        model = PlanEstudio
        fields = ["carrera", "codigo", "nombre", "anio_vigencia", "estado"]
        labels = {"codigo": "Código", "anio_vigencia": "Año de vigencia"}
        widgets = {"carrera": forms.Select(attrs={"class": "form-select"})}


class CursoForm(CodigoUnicoForm):
    activo = forms.ChoiceField(
        choices=[("True", "Activo"), ("False", "Inactivo")], required=False, label="Estado"
    )

    class Meta:
        model = Curso
        fields = ["codigo", "nombre", "creditos", "horas_teoria", "horas_practica", "horas_laboratorio", "activo"]
        labels = {
            "codigo": "Código",
            "creditos": "Créditos",
            "horas_teoria": "Horas de teoría",
            "horas_practica": "Horas de práctica",
            "horas_laboratorio": "Horas de laboratorio",
        }

    def clean_activo(self):
        activo = self.cleaned_data["activo"]
        return activo == "True" if activo else self.instance.activo


class PlanEstudioCursoForm(forms.ModelForm):
    class Meta:
        model = PlanEstudioCurso
        fields = ["curso", "nivel", "obligatorio"]


PlanesDelCursoFormSet = inlineformset_factory(
    Curso,
    PlanEstudioCurso,
    fields=["plan", "nivel"],
    widgets={"plan": forms.Select(attrs={"class": "form-select"})},
    extra=1,
)
