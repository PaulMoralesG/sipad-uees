from datetime import timedelta

from django import forms

from .grilla import duracion
from .models import DisponibilidadDocente
from .services import existe_solapamiento_franja, periodo_abierto_para_disponibilidad


class DisponibilidadDocenteForm(forms.ModelForm):
    class Meta:
        model = DisponibilidadDocente
        fields = ["periodo", "dia_semana", "hora_inicio", "hora_fin"]
        labels = {"periodo": "Período académico", "dia_semana": "Día de la semana"}
        widgets = {
            "periodo": forms.Select(attrs={"class": "form-select"}),
            "dia_semana": forms.Select(attrs={"class": "form-select"}),
            "hora_inicio": forms.TimeInput(format="%H:%M", attrs={"type": "time"}),
            "hora_fin": forms.TimeInput(format="%H:%M", attrs={"type": "time"}),
        }

    def __init__(self, *args, docente, **kwargs):
        self.docente = docente
        super().__init__(*args, **kwargs)

    def clean(self):
        datos = super().clean()
        periodo = datos.get("periodo")
        dia_semana = datos.get("dia_semana")
        hora_inicio = datos.get("hora_inicio")
        hora_fin = datos.get("hora_fin")

        if periodo:
            abierto, mensaje = periodo_abierto_para_disponibilidad(periodo)
            if not abierto:
                self.add_error("periodo", mensaje)

        if hora_inicio and hora_fin and hora_inicio >= hora_fin:
            self.add_error("hora_fin", "La hora de fin debe ser estrictamente mayor que la hora de inicio.")

        if not self.errors:
            solape = existe_solapamiento_franja(
                docente=self.docente,
                periodo=periodo,
                dia_semana=dia_semana,
                hora_inicio=hora_inicio,
                hora_fin=hora_fin,
                excluir_pk=self.instance.pk,
            )
            if solape:
                self.add_error(
                    None,
                    f"La franja se solapa con un bloque ya registrado ({solape.hora_inicio:%H:%M} - {solape.hora_fin:%H:%M}).",
                )

        if not self.errors:
            otras = DisponibilidadDocente.objects.filter(docente=self.docente, periodo=periodo).exclude(pk=self.instance.pk)
            nueva = DisponibilidadDocente(hora_inicio=hora_inicio, hora_fin=hora_fin)
            total = sum((duracion(f) for f in otras), duracion(nueva))
            if total > timedelta(hours=self.docente.carga_maxima):
                horas = total.total_seconds() / 3600
                self.add_error(
                    None,
                    f"Superaste tu carga máxima semanal de {self.docente.carga_maxima} horas (quedarían {horas:g}).",
                )

        return datos
