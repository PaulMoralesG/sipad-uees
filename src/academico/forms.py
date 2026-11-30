"""SIPAD: forms.py - Formularios del módulo académico."""
from django import forms
from django.forms import inlineformset_factory
from .models import Campus, Carrera, Curso, Facultad, PlanEstudio, PlanEstudioCurso


class CodigoUnicoForm(forms.ModelForm):
    """Clase base para formularios que requieren un código único en el modelo."""    
    def clean_codigo(self):
        """Valida y normaliza el código único del registro."""
        codigo = self.cleaned_data["codigo"].strip().upper()
        modelo = self._meta.model  # pylint: disable=no-member
        registrados = modelo.objects.filter(codigo__iexact=codigo).exclude(pk=self.instance.pk)
        if registrados.exists():
            raise forms.ValidationError(f"Ya existe un registro con el código '{codigo}'.")
        return codigo


class CampusForm(forms.ModelForm):
    """Formulario para crear y actualizar campus."""

    class Meta:  # pylint: disable=too-few-public-methods
        """Configuración del formulario de campus."""

        model = Campus
        fields = ["institucion", "nombre", "ciudad"]
        labels = {"institucion": "Institución"}
        widgets = {"institucion": forms.Select(attrs={"class": "form-select"})}


class FacultadForm(CodigoUnicoForm):
    """Formulario para crear y actualizar facultades."""

    class Meta:  # pylint: disable=too-few-public-methods
        """Configuración del formulario de facultades."""

        model = Facultad
        fields = ["institucion", "codigo", "nombre"]
        labels = {"institucion": "Institución", "codigo": "Código"}
        widgets = {"institucion": forms.Select(attrs={"class": "form-select"})}


class CarreraForm(CodigoUnicoForm):
    """Formulario para crear y actualizar carreras."""

    class Meta:  # pylint: disable=too-few-public-methods
        """Configuración del formulario de carreras."""

        model = Carrera
        fields = ["facultad", "codigo", "nombre", "modalidad"]
        labels = {"codigo": "Código"}
        widgets = {
            "facultad": forms.Select(attrs={"class": "form-select"}),
            "modalidad": forms.Select(attrs={"class": "form-select"}),
        }


class PlanEstudioForm(CodigoUnicoForm):
    """Formulario para crear y actualizar planes de estudio."""

    class Meta:  # pylint: disable=too-few-public-methods
        """Configuración del formulario de planes de estudio."""

        model = PlanEstudio
        fields = ["carrera", "codigo", "nombre", "anio_vigencia", "activo"]
        labels = {"codigo": "Código", "nombre": "Nombre", "anio_vigencia": "Año de vigencia", "activo": "Activo"}
        widgets = {"carrera": forms.Select(attrs={"class": "form-select"})}


class CursoForm(CodigoUnicoForm):
    """Formulario para crear y actualizar cursos.

    Los planes de estudio del curso (con su nivel) se gestionan con
    ``PlanesDelCursoFormSet``; no se duplica aquí esa relación para evitar
    que ambos mecanismos se pisen al guardar.
    """

    class Meta:  # pylint: disable=too-few-public-methods
        """Configuración del formulario de cursos."""
        model = Curso
        fields = ["codigo",
                  "nombre",
                  "creditos",
                  "horas_teoria",
                  "horas_practica",
                  "horas_laboratorio",
                  "activo"]
        labels = {
            "codigo": "Código",
            "nombre": "Nombre",
            "creditos": "Créditos",
            "horas_teoria": "Horas de teoría",
            "horas_practica": "Horas de práctica",
            "horas_laboratorio": "Horas de laboratorio",
            "activo": "Activo",
        }

    def clean(self):
        datos = super().clean()
        campos_horas = ("horas_teoria", "horas_practica", "horas_laboratorio")
        if all(campo in datos for campo in campos_horas) and not any(datos[campo] for campo in campos_horas):
            raise forms.ValidationError("La suma de horas de teoría, práctica y laboratorio debe ser mayor a 0.")
        return datos


class PlanEstudioCursoForm(forms.ModelForm):
    """Formulario para asociar un curso con un plan de estudio."""

    class Meta:  # pylint: disable=too-few-public-methods
        """Configuración del formulario de relación curso-plan."""

        model = PlanEstudioCurso
        fields = ["curso", "nivel", "obligatorio"]
        labels = {
            "curso": "Curso",
            "nivel": "Nivel",
            "obligatorio": "Obligatorio",
        }

PlanesDelCursoFormSet = inlineformset_factory(
    Curso,
    PlanEstudioCurso,
    fields=["plan_estudio", "nivel"],
    labels={"plan_estudio": "Plan de estudio", "nivel": "Nivel"},
    widgets={"plan_estudio": forms.Select(attrs={"class": "form-select"})},
    extra=1,
)
