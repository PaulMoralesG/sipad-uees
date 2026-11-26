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
        fields = ["institucion", "codigo", "nombre", "ciudad", "direccion", "activo"]
        labels = {"institucion": "Institución", "codigo": "Código", "direccion": "Dirección"}
        widgets = {"institucion": forms.Select(attrs={"class": "form-select"})}


class FacultadForm(CodigoUnicoForm):
    class Meta:
        model = Facultad
        fields = ["institucion", "codigo", "nombre", "activa"]
        labels = {"institucion": "Institución", "codigo": "Código", "activa": "Activa"}
        widgets = {"institucion": forms.Select(attrs={"class": "form-select"})}


class CarreraForm(CodigoUnicoForm):
    class Meta:
        model = Carrera
        fields = ["facultad", "codigo", "nombre", "modalidad", "activa"]
        labels = {"codigo": "Código", "activa": "Activa"}
        widgets = {
            "facultad": forms.Select(attrs={"class": "form-select"}),
            "modalidad": forms.Select(attrs={"class": "form-select"}),
        }


class PlanEstudioForm(CodigoUnicoForm):
    class Meta:
        model = PlanEstudio
        fields = ["carrera", "codigo", "anio_vigencia", "estado"]
        labels = {"codigo": "Código", "anio_vigencia": "Año de vigencia"}
        widgets = {"carrera": forms.Select(attrs={"class": "form-select"})}


class CursoForm(CodigoUnicoForm):
    class Meta:
        model = Curso
        fields = ["codigo", "nombre", "creditos", "horas_teoria", "horas_practica", "horas_laboratorio"]
        labels = {
            "codigo": "Código",
            "creditos": "Créditos",
            "horas_teoria": "Horas de teoría",
            "horas_practica": "Horas de práctica",
        }

    def clean(self):
        datos = super().clean()
        campos_horas = ("horas_teoria", "horas_practica", "horas_laboratorio")
        if all(campo in datos for campo in campos_horas) and not any(datos[campo] for campo in campos_horas):
            raise forms.ValidationError("La suma de horas de teoría, práctica y laboratorio debe ser mayor a 0.")
        return datos


PlanesDelCursoFormSet = inlineformset_factory(
    Curso,
    PlanEstudioCurso,
    fields=["plan", "nivel"],
    widgets={"plan": forms.Select(attrs={"class": "form-select"})},
    extra=1,
)
