"""Demanda académica y paralelos (HU09). Responsable: Edwin Baque."""
from django.core.validators import MinValueValidator
from django.db import models

from academico.models import Campus, Carrera, Curso, Jornada, PeriodoAcademico


class Demanda(models.Model):
    periodo = models.ForeignKey(PeriodoAcademico, on_delete=models.CASCADE, related_name="demandas")
    curso = models.ForeignKey(Curso, on_delete=models.PROTECT)
    carrera = models.ForeignKey(Carrera, on_delete=models.PROTECT)
    jornada = models.ForeignKey(Jornada, on_delete=models.PROTECT)
    campus = models.ForeignKey(Campus, on_delete=models.PROTECT)
    num_paralelos = models.PositiveSmallIntegerField(validators=[MinValueValidator(1)])
    cupo = models.PositiveSmallIntegerField(validators=[MinValueValidator(1)])

    def __str__(self):
        return f"{self.periodo} – {self.curso} x{self.num_paralelos}"


class Paralelo(models.Model):
    demanda = models.ForeignKey(Demanda, on_delete=models.CASCADE, related_name="paralelos")
    codigo = models.CharField(max_length=10)
    cupo = models.PositiveSmallIntegerField(validators=[MinValueValidator(1)])

    def __str__(self):
        return f"{self.demanda.curso.codigo}-{self.codigo}"
