"""Datos base de SIPAD: estructura institucional, oferta académica, docentes y recursos.

Responsable del módulo: Cristian Mejía (pantallas HU03–HU06, HU08).
Modelos de datos: Alejandro Salgado (Arquitectura y BD).
"""
from uuid import uuid4

from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import Q
from django.db.models.functions import Lower

from .validacion import franja_solapa_otra


# ---------- Estructura institucional (HU03) ----------
class Institucion(models.Model):
    nombre = models.CharField(max_length=150)
    ruc = models.CharField(max_length=13, unique=True, blank=True, null=True)
    direccion = models.CharField(max_length=200, blank=True)

    class Meta:
        verbose_name = "institución"
        verbose_name_plural = "instituciones"

    def __str__(self):
        return self.nombre


class Facultad(models.Model):
    institucion = models.ForeignKey(Institucion, on_delete=models.PROTECT, related_name="facultades")
    codigo = models.CharField(max_length=20, unique=True)
    nombre = models.CharField(max_length=150)

    class Meta:
        verbose_name_plural = "facultades"
        ordering = ["nombre"]
        constraints = [models.UniqueConstraint(Lower("codigo"), name="uq_facultad_codigo_ci")]

    def __str__(self):
        return self.nombre


class Departamento(models.Model):
    facultad = models.ForeignKey(Facultad, on_delete=models.PROTECT, related_name="departamentos")
    nombre = models.CharField(max_length=150)

    def __str__(self):
        return self.nombre


class Carrera(models.Model):
    MODALIDADES = [("Presencial", "Presencial"), ("Online", "Online"), ("Híbrida", "Híbrida")]
    facultad = models.ForeignKey(Facultad, on_delete=models.PROTECT, related_name="carreras")
    codigo = models.CharField(max_length=20, unique=True)
    nombre = models.CharField(max_length=150)
    modalidad = models.CharField(max_length=30, choices=MODALIDADES, default="Presencial")

    class Meta:
        ordering = ["nombre"]
        constraints = [models.UniqueConstraint(Lower("codigo"), name="uq_carrera_codigo_ci")]

    def __str__(self):
        return self.nombre


def generar_codigo_campus():
    return f"C-{uuid4().hex[:18].upper()}"


class Campus(models.Model):
    institucion = models.ForeignKey(Institucion, on_delete=models.PROTECT, related_name="campus")
    nombre = models.CharField(max_length=100)
    ciudad = models.CharField(max_length=80, blank=True)
    codigo = models.CharField(max_length=20, default=generar_codigo_campus)

    class Meta:
        verbose_name_plural = "campus"
        constraints = [models.UniqueConstraint(Lower("codigo"), name="uq_campus_codigo_ci")]

    def __str__(self):
        return self.nombre


# ---------- Oferta académica (HU04, HU05) ----------
class Curso(models.Model):
    codigo = models.CharField(max_length=20, unique=True)
    nombre = models.CharField(max_length=150)
    creditos = models.PositiveSmallIntegerField(validators=[MinValueValidator(1)])
    horas_teoria = models.PositiveSmallIntegerField(default=0)
    horas_practica = models.PositiveSmallIntegerField(default=0)
    horas_laboratorio = models.PositiveSmallIntegerField(default=0)
    activo = models.BooleanField(default=True)
    tipos_uso_admitidos = models.ManyToManyField(
        "TipoUso",
        through="CursoTipoUso",
        related_name="cursos",
        blank=True,
    )

    class Meta:
        ordering = ["codigo"]
        constraints = [
            models.CheckConstraint(
                condition=Q(horas_teoria__gt=0) | Q(horas_practica__gt=0) | Q(horas_laboratorio__gt=0),
                name="ck_curso_horas_positivas",
                violation_error_message="La suma de horas de teoría, práctica y laboratorio debe ser mayor a 0.",
            ),
        ]

    @property
    def horas_semanales(self):
        return self.horas_teoria + self.horas_practica + self.horas_laboratorio

    @property
    def total_horas(self):
        return self.horas_semanales

    def __str__(self):
        return f"{self.codigo} – {self.nombre}"


class PlanEstudio(models.Model):
    carrera = models.ForeignKey(Carrera, on_delete=models.PROTECT, related_name="planes")
    codigo = models.CharField(max_length=20, unique=True)
    nombre = models.CharField(max_length=150, blank=True)
    anio_vigencia = models.PositiveSmallIntegerField()
    estado = models.CharField(max_length=20, default="Vigente")
    cursos = models.ManyToManyField(Curso, through="PlanEstudioCurso", related_name="planes")

    class Meta:
        verbose_name = "plan de estudio"
        verbose_name_plural = "planes de estudio"

    def __str__(self):
        return f"{self.codigo} ({self.carrera})"


class PlanEstudioCurso(models.Model):
    plan = models.ForeignKey(PlanEstudio, on_delete=models.CASCADE)
    curso = models.ForeignKey(Curso, on_delete=models.PROTECT)
    nivel = models.PositiveSmallIntegerField(validators=[MinValueValidator(1)])
    obligatorio = models.BooleanField(default=True)

    class Meta:
        unique_together = ("plan", "curso")
        verbose_name = "curso del plan"
        verbose_name_plural = "cursos del plan"


class Jornada(models.Model):
    nombre = models.CharField(max_length=40)
    hora_inicio = models.TimeField()
    hora_fin = models.TimeField()

    def clean(self):
        if self.hora_inicio and self.hora_fin and self.hora_inicio >= self.hora_fin:
            raise ValidationError("La hora de inicio debe ser menor que la hora de fin.")
        if self.pk and self.hora_inicio and self.hora_fin:
            fuera = self.franjas.filter(
                models.Q(hora_inicio__lt=self.hora_inicio) | models.Q(hora_fin__gt=self.hora_fin)
            )
            if fuera:
                tramos = ", ".join(f"{f.hora_inicio:%H:%M}–{f.hora_fin:%H:%M}" for f in fuera)
                raise ValidationError(f"Hay franjas fuera de ese horario: {tramos}.")

    def __str__(self):
        return f"{self.nombre} ({self.hora_inicio:%H:%M}–{self.hora_fin:%H:%M})"


class Franja(models.Model):
    """Tramo horario dentro de una jornada. Los tramos de la misma jornada no se cruzan."""

    jornada = models.ForeignKey(Jornada, on_delete=models.CASCADE, related_name="franjas")
    hora_inicio = models.TimeField()
    hora_fin = models.TimeField()

    class Meta:
        ordering = ["hora_inicio", "hora_fin"]
        verbose_name = "franja"
        verbose_name_plural = "franjas"

    def clean(self):
        if self.hora_inicio and self.hora_fin and self.hora_inicio >= self.hora_fin:
            raise ValidationError("La hora de inicio de la franja debe ser menor que la hora de fin.")
        if not self.jornada_id or not self.hora_inicio or not self.hora_fin:
            return
        jornada = self.jornada
        if self.hora_inicio < jornada.hora_inicio or self.hora_fin > jornada.hora_fin:
            raise ValidationError(
                f"La franja debe estar dentro de la jornada {jornada.nombre} "
                f"({jornada.hora_inicio:%H:%M}–{jornada.hora_fin:%H:%M})."
            )
        for numero, otra in enumerate(Franja.objects.filter(jornada_id=self.jornada_id), start=1):
            if otra.pk == self.pk:
                continue
            if franja_solapa_otra(self.hora_inicio, self.hora_fin, otra.hora_inicio, otra.hora_fin):
                raise ValidationError(
                    f"La franja se solapa con {jornada.nombre} {numero} "
                    f"({otra.hora_inicio:%H:%M}–{otra.hora_fin:%H:%M})."
                )

    def __str__(self):
        return f"{self.jornada.nombre} {self.hora_inicio:%H:%M}–{self.hora_fin:%H:%M}"


class PeriodoAcademico(models.Model):
    ESTADOS = [("Planificación", "Planificación"), ("En curso", "En curso"), ("Cerrado", "Cerrado")]
    codigo = models.CharField(max_length=20, unique=True)
    fecha_inicio = models.DateField()
    fecha_fin = models.DateField()
    fecha_limite_disponibilidad = models.DateField(blank=True, null=True)
    estado = models.CharField(max_length=20, choices=ESTADOS, default="Planificación")

    class Meta:
        verbose_name = "período académico"
        verbose_name_plural = "períodos académicos"
        ordering = ["-fecha_inicio"]

    def clean(self):
        if self.fecha_inicio and self.fecha_fin and self.fecha_inicio >= self.fecha_fin:
            raise ValidationError("La fecha de inicio debe ser anterior a la fecha de fin.")

    def __str__(self):
        return self.codigo


# ---------- Docentes (HU06) ----------
class Docente(models.Model):
    departamento = models.ForeignKey(Departamento, on_delete=models.PROTECT, related_name="docentes")
    cedula = models.CharField(max_length=10, unique=True)
    nombres = models.CharField(max_length=150)
    email = models.EmailField(unique=True)
    tipo_contrato = models.CharField(max_length=30)
    carga_maxima = models.PositiveSmallIntegerField(help_text="Horas semanales", validators=[MinValueValidator(1)])
    campus = models.ManyToManyField(Campus, related_name="docentes", blank=True)
    cursos = models.ManyToManyField(Curso, through="DocenteCurso", related_name="docentes", blank=True)

    class Meta:
        ordering = ["nombres"]

    def __str__(self):
        return self.nombres


class DocenteCurso(models.Model):
    docente = models.ForeignKey(Docente, on_delete=models.CASCADE)
    curso = models.ForeignKey(Curso, on_delete=models.CASCADE)
    prioridad = models.PositiveSmallIntegerField(default=1)

    class Meta:
        unique_together = ("docente", "curso")
        verbose_name = "curso habilitado"
        verbose_name_plural = "cursos habilitados"


class DocenteValorHora(models.Model):
    docente = models.ForeignKey(Docente, on_delete=models.CASCADE, related_name="valores_hora")
    periodo = models.ForeignKey(PeriodoAcademico, on_delete=models.CASCADE)
    valor_hora = models.DecimalField(max_digits=8, decimal_places=2)
    evaluacion = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)

    class Meta:
        unique_together = ("docente", "periodo")
        verbose_name = "valor hora del docente"
        verbose_name_plural = "valores hora de docentes"


# ---------- Recursos físicos (HU08) ----------
class TipoUso(models.Model):
    nombre = models.CharField(max_length=60, unique=True)

    class Meta:
        verbose_name = "tipo de uso"
        verbose_name_plural = "tipos de uso"

    def __str__(self):
        return self.nombre


class CursoTipoUso(models.Model):
    curso = models.ForeignKey(Curso, on_delete=models.CASCADE)
    tipo_uso = models.ForeignKey(TipoUso, on_delete=models.PROTECT)

    class Meta:
        db_table = "curso_tipo_uso"
        verbose_name = "tipo de uso admitido"
        verbose_name_plural = "tipos de uso admitidos"
        constraints = [
            models.UniqueConstraint(fields=["curso", "tipo_uso"], name="uq_curso_tipo_uso"),
        ]

    def __str__(self):
        return f"{self.curso.codigo} – {self.tipo_uso}"


class Recurso(models.Model):
    campus = models.ForeignKey(Campus, on_delete=models.PROTECT, related_name="recursos")
    codigo = models.CharField(max_length=20)
    capacidad = models.PositiveSmallIntegerField(validators=[MinValueValidator(1)])
    tipos_uso = models.ManyToManyField(TipoUso, related_name="recursos")

    class Meta:
        unique_together = ("campus", "codigo")
        verbose_name = "recurso físico"
        verbose_name_plural = "recursos físicos"

    def __str__(self):
        return f"{self.codigo} – {self.campus} ({self.capacidad})"
