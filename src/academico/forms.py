from django import forms
from .models import Campus, Facultad, Carrera, PlanEstudio, Curso

class CampusForm(forms.ModelForm):
    """Form for creating and updating campus records."""

    class Meta:
        model = Campus
        fields = ["codigo", "nombre", "ciudad", "direccion", "activo"]
        widgets = {
            "codigo": forms.TextInput(attrs={"class": "form-control", "placeholder": "Ej. SAM"}),
            "nombre": forms.TextInput(attrs={"class": "form-control", "placeholder": "Ej. Campus Samborondón"}),
            "ciudad": forms.TextInput(attrs={"class": "form-control", "placeholder": "Ej. Samborondón"}),
            "direccion": forms.TextInput(attrs={"class": "form-control", "placeholder": "Km 2.5 Vía a Samborondón"}),
            "activo": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }

    def clean_codigo(self):
        codigo = self.cleaned_data["codigo"].strip().upper()
        qs = Campus.objects.filter(codigo__iexact=codigo)
        if self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise forms.ValidationError(f"Ya existe un campus registrado con el código '{codigo}'.")
        return codigo


class FacultadForm(forms.ModelForm):
    class Meta:
        model = Facultad
        fields = ["campus", "codigo", "nombre", "decano", "activo"]
        widgets = {
            "campus": forms.Select(attrs={"class": "form-select"}),
            "codigo": forms.TextInput(attrs={"class": "form-control", "placeholder": "Ej. FING"}),
            "nombre": forms.TextInput(attrs={"class": "form-control", "placeholder": "Ej. Facultad de Ingeniería"}),
            "decano": forms.TextInput(attrs={"class": "form-control", "placeholder": "Nombre del decano/a"}),
            "activo": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }

    def clean_codigo(self):
        codigo = self.cleaned_data["codigo"].strip().upper()
        qs = Facultad.objects.filter(codigo__iexact=codigo)
        if self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise forms.ValidationError(f"Ya existe una facultad registrada con el código '{codigo}'.")
        return codigo


class CarreraForm(forms.ModelForm):
    class Meta:
        model = Carrera
        fields = ["facultad", "codigo", "nombre", "modalidad", "duracion_semestres", "activo"]
        widgets = {
            "facultad": forms.Select(attrs={"class": "form-select"}),
            "codigo": forms.TextInput(attrs={"class": "form-control", "placeholder": "Ej. ICOMP"}),
            "nombre": forms.TextInput(attrs={"class": "form-control", "placeholder": "Ej. Ingeniería en Computación"}),
            "modalidad": forms.Select(attrs={"class": "form-select"}),
            "duracion_semestres": forms.NumberInput(attrs={"class": "form-control", "min": 1, "max": 12}),
            "activo": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }

    def clean_codigo(self):
        codigo = self.cleaned_data["codigo"].strip().upper()
        qs = Carrera.objects.filter(codigo__iexact=codigo)
        if self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise forms.ValidationError(f"Ya existe una carrera registrada con el código '{codigo}'.")
        return codigo

class PlanEstudioForm(forms.ModelForm):
    class Meta:
        model = PlanEstudio
        fields = ["carrera", "codigo", "nombre", "anio_vigencia", "vigente"]
        widgets = {
            "carrera": forms.Select(attrs={"class": "form-select"}),
            "codigo": forms.TextInput(attrs={"class": "form-control", "placeholder": "Ej. ICOMP-2026"}),
            "nombre": forms.TextInput(attrs={"class": "form-control", "placeholder": "Ej. Malla Curricular Rediseño 2026"}),
            "anio_vigencia": forms.NumberInput(attrs={"class": "form-control", "min": 2000, "max": 2100}),
            "vigente": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }

    def clean_codigo(self):
        codigo = self.cleaned_data["codigo"].strip().upper()
        qs = PlanEstudio.objects.filter(codigo__iexact=codigo)
        if self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise forms.ValidationError(f"Ya existe un plan de estudio registrado con el código '{codigo}'.")
        return codigo


class CursoForm(forms.ModelForm):
    class Meta:
        model = Curso
        fields = [
            "plan_estudio",
            "codigo",
            "nombre",
            "nivel",
            "creditos",
            "horas_teoricas",
            "horas_practicas",
            "tipo_aula_requerida",
            "activo",
        ]
        widgets = {
            "plan_estudio": forms.Select(attrs={"class": "form-select"}),
            "codigo": forms.TextInput(attrs={"class": "form-control", "placeholder": "Ej. COMP-301"}),
            "nombre": forms.TextInput(attrs={"class": "form-control", "placeholder": "Ej. Ingeniería de Software I"}),
            "nivel": forms.NumberInput(attrs={"class": "form-control", "min": 1, "max": 12}),
            "creditos": forms.NumberInput(attrs={"class": "form-control", "min": 1, "max": 20}),
            "horas_teoricas": forms.NumberInput(attrs={"class": "form-control", "min": 0, "max": 20}),
            "horas_practicas": forms.NumberInput(attrs={"class": "form-control", "min": 0, "max": 20}),
            "tipo_aula_requerida": forms.Select(attrs={"class": "form-select"}),
            "activo": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }

    def clean_codigo(self):
        codigo = self.cleaned_data["codigo"].strip().upper()
        qs = Curso.objects.filter(codigo__iexact=codigo)
        if self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise forms.ValidationError(f"Ya existe un curso registrado con el código '{codigo}'.")
        return codigo

    def clean(self):
        cleaned_data = super().clean()
        plan = cleaned_data.get("plan_estudio")
        nivel = cleaned_data.get("nivel")
        ht = cleaned_data.get("horas_teoricas") or 0
        hp = cleaned_data.get("horas_practicas") or 0

        if plan and nivel:
            max_semestres = plan.carrera.duracion_semestres
            if nivel < 1 or nivel > max_semestres:
                self.add_error(
                    "nivel",
                    f"El nivel debe estar entre 1 y {max_semestres} (duración de {plan.carrera.nombre}).",
                )

        if (ht + hp) <= 0:
            raise forms.ValidationError("La suma de horas teóricas y horas prácticas del curso debe ser mayor a 0.")

        return cleaned_data        