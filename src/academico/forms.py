from django import forms
from .models import Campus, Facultad, Carrera


class CampusForm(forms.ModelForm):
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