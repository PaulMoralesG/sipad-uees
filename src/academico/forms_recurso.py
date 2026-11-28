from django import forms

from .models import Recurso, TipoUso


class RecursoForm(forms.ModelForm):
    class Meta:
        model = Recurso
        fields = ["campus", "codigo", "capacidad", "tipos_uso"]
        widgets = {"tipos_uso": forms.CheckboxSelectMultiple}
        error_messages = {"capacidad": {"min_value": "La capacidad debe ser mayor que cero."}}

    def clean_codigo(self):
        return self.cleaned_data["codigo"].strip().upper()


class TipoUsoForm(forms.ModelForm):
    class Meta:
        model = TipoUso
        fields = ["nombre"]

    def clean_nombre(self):
        nombre = self.cleaned_data["nombre"].strip()
        if TipoUso.objects.filter(nombre__iexact=nombre).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError("Ya existe ese tipo de uso.")
        return nombre
