from django import forms

from .models import Campus, Curso, Docente, DocenteCurso, DocenteValorHora, PeriodoAcademico


def guardar_asignaciones(docente, campus, cursos):
    """Reemplaza campus y cursos habilitados sin perder la prioridad de los que siguen."""
    docente.campus.set(campus)
    ids = {curso.pk for curso in cursos}
    vinculos = DocenteCurso.objects.filter(docente=docente)
    vinculos.exclude(curso_id__in=ids).delete()
    actuales = set(vinculos.values_list("curso_id", flat=True))
    DocenteCurso.objects.bulk_create(
        [DocenteCurso(docente=docente, curso=curso) for curso in cursos if curso.pk not in actuales]
    )


class AsignacionesForm(forms.Form):
    """Campus (uno o más) y cursos que el docente puede dictar (SIPAD-83)."""

    campus = forms.ModelMultipleChoiceField(
        queryset=Campus.objects.order_by("nombre"),
        widget=forms.CheckboxSelectMultiple,
        label="Campus",
        help_text="Puede tener varios.",
        error_messages={"required": "Elige al menos un campus."},
    )
    cursos = forms.ModelMultipleChoiceField(
        queryset=Curso.objects.order_by("nombre"),
        widget=forms.CheckboxSelectMultiple,
        required=False,
        label="Cursos que puede dictar",
    )


class DocenteForm(forms.ModelForm):
    campus = AsignacionesForm.base_fields["campus"]
    cursos = AsignacionesForm.base_fields["cursos"]
    periodo_valor = forms.ModelChoiceField(
        queryset=PeriodoAcademico.objects.none(), required=False, label="Período del valor hora",
        empty_label="Selecciona...",
    )
    valor_hora = forms.DecimalField(
        required=False, min_value=0, max_digits=8, decimal_places=2, label="Valor hora (USD)",
        help_text="Se guarda por período académico. Para otro período, edita al docente.",
    )

    field_order = [
        "cedula", "nombres", "departamento", "email", "tipo_contrato", "carga_maxima",
        "campus", "cursos", "periodo_valor", "valor_hora",
    ]

    class Meta:
        model = Docente
        fields = ["cedula", "nombres", "departamento", "email", "tipo_contrato", "carga_maxima"]
        labels = {
            "cedula": "Cédula",
            "nombres": "Nombres y apellidos",
            "email": "Correo",
            "tipo_contrato": "Tipo de contrato",
            "carga_maxima": "Carga máxima",
        }
        widgets = {"nombres": forms.TextInput(attrs={"placeholder": "Escribe el nombre completo"})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["departamento"].empty_label = "Selecciona..."
        periodos = PeriodoAcademico.objects.order_by("-fecha_inicio")
        self.fields["periodo_valor"].queryset = periodos
        ultimo = periodos.first()
        # El valor hora es obligatorio en cuanto existe un período donde guardarlo.
        self.fields["periodo_valor"].required = self.fields["valor_hora"].required = ultimo is not None
        self.fields["periodo_valor"].initial = ultimo.pk if ultimo else None
        if self.instance.pk:
            self.fields["cedula"].disabled = True
            self.initial["campus"] = list(self.instance.campus.all())
            self.initial["cursos"] = list(self.instance.cursos.all())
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
            guardar_asignaciones(docente, self.cleaned_data["campus"], self.cleaned_data["cursos"])
            periodo = self.cleaned_data.get("periodo_valor")
            valor = self.cleaned_data.get("valor_hora")
            if periodo is not None and valor is not None:
                DocenteValorHora.objects.update_or_create(
                    docente=docente, periodo=periodo, defaults={"valor_hora": valor}
                )
        return docente
