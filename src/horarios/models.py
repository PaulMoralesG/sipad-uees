"""Horarios y asignaciones (HU10–HU13, HU16).

Motor de generación y validación de choques: Carlos Cabrera (horarios/motor/).
Vistas de calendario, aprobación y publicación: Steven Montenegro.
"""
from django.core.exceptions import ValidationError
from django.db import models

from academico.models import Carrera, Docente, PeriodoAcademico, Recurso
from demanda.models import Paralelo
from disponibilidad.models import DIAS


class Horario(models.Model):
    ESTADOS = [
        ("Borrador", "Borrador"),
        ("En revisión", "En revisión"),
        ("Aprobado", "Aprobado"),
        ("Publicado", "Publicado"),
        ("Rechazado", "Rechazado"),
    ]
    periodo = models.ForeignKey(PeriodoAcademico, on_delete=models.CASCADE, related_name="horarios")
    carrera = models.ForeignKey(Carrera, on_delete=models.PROTECT, related_name="horarios")
    version = models.PositiveSmallIntegerField(default=1)
    estado = models.CharField(max_length=20, choices=ESTADOS, default="Borrador")
    observacion = models.TextField(blank=True)

    class Meta:
        unique_together = ("periodo", "carrera", "version")

    def __str__(self):
        return f"{self.carrera} – {self.periodo} v{self.version} ({self.estado})"


class AsignacionHorario(models.Model):
    horario = models.ForeignKey(Horario, on_delete=models.CASCADE, related_name="asignaciones")
    paralelo = models.ForeignKey(Paralelo, on_delete=models.CASCADE)
    docente = models.ForeignKey(Docente, on_delete=models.PROTECT)
    recurso = models.ForeignKey(Recurso, on_delete=models.PROTECT)
    dia_semana = models.PositiveSmallIntegerField(choices=DIAS)
    hora_inicio = models.TimeField()
    hora_fin = models.TimeField()

    class Meta:
        verbose_name = "asignación de horario"
        verbose_name_plural = "asignaciones de horario"
        ordering = ["dia_semana", "hora_inicio"]

    def clean(self):
        if self.hora_inicio and self.hora_fin and self.hora_inicio >= self.hora_fin:
            raise ValidationError("La hora de inicio debe ser menor que la hora de fin.")

    def __str__(self):
        return f"{self.paralelo} · {self.docente} · {self.recurso} · {self.get_dia_semana_display()} {self.hora_inicio:%H:%M}"
