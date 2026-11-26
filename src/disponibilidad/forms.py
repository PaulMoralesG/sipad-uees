from django import forms
from .models import DisponibilidadDocente
from .services import existe_solapamiento_franja, periodo_abierto_para_disponibilidad


class DisponibilidadDocenteForm(forms.ModelForm):
    class Meta:
        model = DisponibilidadDocente
        fields = ["periodo", "dia_semana", "hora_inicio", "hora_fin", "observacion"]
        widgets = {
            "periodo": forms.Select(attrs={"class": "form-select"}),
            "dia_semana": forms.Select(attrs={"class": "form-select"}),
            "hora_inicio": forms.TimeInput(attrs={"class": "form-control", "type": "time"}),
            "hora_fin": forms.TimeInput(attrs={"class": "form-control", "type": "time"}),
            "observacion": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "Opcional (ej. Preferencia presencial)"}
            ),
        }

    def __init__(self, *args, docente=None, **kwargs):
        self.docente = docente
        super().__init__(*args, **kwargs)
        # Mantener solo el campo observacion si existe en el modelo
        if "observacion" not in [f.name for f in DisponibilidadDocente._meta.get_fields()]:
            self.fields.pop("observacion", None)

    def clean(self):
        cleaned_data = super().clean()
        periodo = cleaned_data.get("periodo")
        dia_semana = cleaned_data.get("dia_semana")
        hora_inicio = cleaned_data.get("hora_inicio")
        hora_fin = cleaned_data.get("hora_fin")

        if hora_inicio and hora_fin and hora_inicio >= hora_fin:
            self.add_error("hora_fin", "La hora de fin debe ser estrictamente mayor que la hora de inicio.")

        if periodo:
            abierto, msg_plazo = periodo_abierto_para_disponibilidad(periodo)
            if not abierto:
                raise forms.ValidationError(msg_plazo)

        if self.docente and periodo and dia_semana is not None and hora_inicio and hora_fin and hora_inicio < hora_fin:
            solape = existe_solapamiento_franja(
                docente=self.docente,
                periodo=periodo,
                dia_semana=dia_semana,
                hora_inicio=hora_inicio,
                hora_fin=hora_fin,
                excluir_pk=self.instance.pk,
            )
            if solape:
                raise forms.ValidationError(
                    f"La franja se solapa con un bloque ya registrado ({solape.hora_inicio:%H:%M} - {solape.hora_fin:%H:%M})."
                )

        return cleaned_data