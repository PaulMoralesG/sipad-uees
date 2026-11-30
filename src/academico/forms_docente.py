from django import forms

from .models import Docente, DocenteValorHora, PeriodoAcademico


class DocenteForm(forms.ModelForm):
    periodo_valor = forms.ModelChoiceField(
        queryset=PeriodoAcademico.objects.none(), required=False, label="Período del valor hora",
    )
    valor_hora = forms.DecimalField(
        required=False, min_value=0, max_digits=8, decimal_places=2, label="Valor hora",
    )

    class Meta:
        model = Docente
        fields = ["departamento", "cedula", "nombres", "email", "tipo_contrato", "carga_maxima"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["periodo_valor"].queryset = PeriodoAcademico.objects.order_by("-fecha_inicio")
        if self.instance.pk:
            valor = self.instance.valores_hora.order_by("-periodo__fecha_inicio").first()
            if valor is not None:
                self.fields["periodo_valor"].initial = valor.periodo_id
                self.fields["valor_hora"].initial = valor.valor_hora

    def clean_cedula(self):
        cedula = self.cleaned_data["cedula"].strip()
        if Docente.objects.filter(cedula=cedula).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError("Ya existe un docente con esa cédula.")
        return cedula

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if Docente.objects.filter(email__iexact=email).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError("Ya existe un docente con ese correo.")
        return email

    def clean(self):
        datos = super().clean()
        if (datos.get("periodo_valor") is None) != (datos.get("valor_hora") is None):
            raise forms.ValidationError("Indica juntos el período y el valor hora.")
        return datos

    def save(self, commit=True):
        docente = super().save(commit=commit)
        if commit:
            periodo = self.cleaned_data.get("periodo_valor")
            valor = self.cleaned_data.get("valor_hora")
            if periodo is not None and valor is not None:
                DocenteValorHora.objects.update_or_create(
                    docente=docente, periodo=periodo, defaults={"valor_hora": valor}
                )
        return docente
