"""Demanda académica y paralelos (HU09). Responsable: Edwin Baque."""
from django.core.exceptions import ValidationError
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

    class Meta:
        verbose_name = "demanda académica"
        verbose_name_plural = "demandas académicas"
        ordering = ["-periodo__fecha_inicio", "carrera__codigo", "curso__codigo"]
        constraints = [
            models.UniqueConstraint(
                fields=["periodo", "curso", "carrera", "jornada", "campus"],
                name="uq_demanda_periodo_curso_carrera_jornada_campus",
            )
        ]

    def clean(self):
        errores = {}
        if self.num_paralelos is None or self.num_paralelos <= 0:
            errores["num_paralelos"] = "El número de paralelos debe ser mayor que cero."
        if self.cupo is None or self.cupo <= 0:
            errores["cupo"] = "El cupo por paralelo debe ser mayor que cero."
        if errores:
            raise ValidationError(errores)

    def __str__(self):
        return f"{self.periodo} – {self.curso} x{self.num_paralelos}"


class Paralelo(models.Model):
    demanda = models.ForeignKey(Demanda, on_delete=models.CASCADE, related_name="paralelos")
    codigo = models.CharField(max_length=10)
    cupo = models.PositiveSmallIntegerField(validators=[MinValueValidator(1)])

    class Meta:
        verbose_name = "paralelo"
        verbose_name_plural = "paralelos"
        ordering = ["codigo"]
        constraints = [
            models.UniqueConstraint(
                fields=["demanda", "codigo"],
                name="uq_paralelo_demanda_codigo",
            )
        ]

    def clean(self):
        if self.cupo is None or self.cupo <= 0:
            raise ValidationError({"cupo": "El cupo del paralelo debe ser mayor que cero."})

    def __str__(self):
        return f"{self.demanda.curso.codigo}-{self.codigo}"
