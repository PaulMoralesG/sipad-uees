"""Disponibilidad docente por período (HU07). Responsable: Edwin Baque."""
from django.core.exceptions import ValidationError
from django.db import models

from academico.models import Docente, PeriodoAcademico

DIAS = [(1, "Lunes"), (2, "Martes"), (3, "Miércoles"), (4, "Jueves"), (5, "Viernes"), (6, "Sábado"), (7, "Domingo")]


class DisponibilidadDocente(models.Model):
    docente = models.ForeignKey(Docente, on_delete=models.CASCADE, related_name="disponibilidades")
    periodo = models.ForeignKey(PeriodoAcademico, on_delete=models.CASCADE, related_name="disponibilidades")
    dia_semana = models.PositiveSmallIntegerField(choices=DIAS)
    hora_inicio = models.TimeField()
    hora_fin = models.TimeField()

    class Meta:
        verbose_name = "disponibilidad docente"
        verbose_name_plural = "disponibilidades docentes"
        ordering = ["docente", "dia_semana", "hora_inicio"]

    def clean(self):
        if self.hora_inicio and self.hora_fin and self.hora_inicio >= self.hora_fin:
            raise ValidationError("La hora de inicio debe ser menor que la hora de fin.")

    def __str__(self):
        return f"{self.docente} – {self.get_dia_semana_display()} {self.hora_inicio:%H:%M}-{self.hora_fin:%H:%M}"
