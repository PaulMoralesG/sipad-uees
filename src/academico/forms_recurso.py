from django import forms

from .models import Recurso, TipoUso


class RecursoForm(forms.ModelForm):
    class Meta:
        model = Recurso
        fields = ["codigo", "campus", "capacidad", "tipos_uso"]
        labels = {"codigo": "Código del recurso", "tipos_uso": "Tipos de uso (puedes elegir varios)"}
        widgets = {"campus": forms.Select(attrs={"class": "form-select"}), "tipos_uso": forms.CheckboxSelectMultiple}
        error_messages = {"capacidad": {"min_value": "La capacidad debe ser mayor que cero."}}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["campus"].empty_label = "Selecciona..."

    def clean_codigo(self):
        return self.cleaned_data["codigo"].strip().upper()

    def clean(self):
        datos = super().clean()
        campus, codigo = datos.get("campus"), datos.get("codigo")
        if campus and codigo and (
            Recurso.objects.filter(campus=campus, codigo__iexact=codigo).exclude(pk=self.instance.pk).exists()
        ):
            self.add_error("codigo", "Ya existe un recurso con ese código en este campus.")
        return datos


class TipoUsoForm(forms.ModelForm):
    class Meta:
        model = TipoUso
        fields = ["nombre"]

    def clean_nombre(self):
        nombre = self.cleaned_data["nombre"].strip()
        if TipoUso.objects.filter(nombre__iexact=nombre).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError("Ya existe ese tipo de uso.")
        return nombre
