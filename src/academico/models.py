"""Datos base de SIPAD: estructura institucional, oferta académica, docentes y recursos.

Responsable del módulo: Cristian Mejía (pantallas HU03–HU06, HU08).
Modelos de datos: Alejandro Salgado (Arquitectura y BD).
"""
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models
from django.db.models.functions import Lower


# ---------- Estructura institucional (HU03) ----------
class Institucion(models.Model):
    nombre = models.CharField(max_length=150)
    siglas = models.CharField(max_length=30, blank=True)
    ruc = models.CharField(max_length=13, unique=True, blank=True, null=True)
    direccion = models.CharField(max_length=200, blank=True)

    class Meta:
        verbose_name = "institución"
        verbose_name_plural = "instituciones"

    def __str__(self):
        return self.siglas or self.nombre


class Facultad(models.Model):
    institucion = models.ForeignKey(Institucion, on_delete=models.PROTECT, related_name="facultades")
    codigo = models.CharField(max_length=20, unique=True)
    nombre = models.CharField(max_length=150)
    activa = models.BooleanField(default=True)

    class Meta:
        verbose_name = "facultad"
        verbose_name_plural = "facultades"
        ordering = ["codigo"]
        constraints = [models.UniqueConstraint(Lower("codigo"), name="academico_facultad_codigo_ci_unique")]

    def clean(self):
        if self.codigo:
            self.codigo = self.codigo.strip().upper()
            qs = Facultad.objects.filter(codigo__iexact=self.codigo)
            if self.pk:
                qs = qs.exclude(pk=self.pk)
            if qs.exists():
                raise ValidationError({"codigo": f"Ya existe una facultad con el código '{self.codigo}'."})

    def __str__(self):
        return f"{self.codigo} - {self.nombre}"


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
    activa = models.BooleanField(default=True)
    modalidad = models.CharField(max_length=30, choices=MODALIDADES, default="Presencial")

    class Meta:
        verbose_name = "carrera"
        verbose_name_plural = "carreras"
        ordering = ["codigo"]
        constraints = [models.UniqueConstraint(Lower("codigo"), name="academico_carrera_codigo_ci_unique")]

    def clean(self):
        if self.codigo:
            self.codigo = self.codigo.strip().upper()
            qs = Carrera.objects.filter(codigo__iexact=self.codigo)
            if self.pk:
                qs = qs.exclude(pk=self.pk)
            if qs.exists():
                raise ValidationError({"codigo": f"Ya existe una carrera con el código '{self.codigo}'."})

    def __str__(self):
        return f"{self.codigo} - {self.nombre}"


class Campus(models.Model):
    institucion = models.ForeignKey(Institucion, on_delete=models.CASCADE, related_name="campus")
    codigo = models.CharField(max_length=20, unique=True)
    nombre = models.CharField(max_length=150)
    direccion = models.CharField(max_length=250, blank=True)
    activo = models.BooleanField(default=True)

    class Meta:
        verbose_name = "campus"
        verbose_name_plural = "campus"
        ordering = ["codigo"]
        constraints = [models.UniqueConstraint(Lower("codigo"), name="academico_campus_codigo_ci_unique")]

    def clean(self):
        if self.codigo:
            self.codigo = self.codigo.strip().upper()
            qs = Campus.objects.filter(codigo__iexact=self.codigo)
            if self.pk:
                qs = qs.exclude(pk=self.pk)
            if qs.exists():
                raise ValidationError({"codigo": f"Ya existe un campus con el código '{self.codigo}'."})

    def __str__(self):
        return f"{self.codigo} - {self.nombre}"


# ---------- Oferta académica (HU04, HU05) ----------
class Curso(models.Model):
    codigo = models.CharField(max_length=20, unique=True)
    nombre = models.CharField(max_length=150)
    creditos = models.PositiveSmallIntegerField(validators=[MinValueValidator(1)])
    horas_teoria = models.PositiveSmallIntegerField(default=0)
    horas_practica = models.PositiveSmallIntegerField(default=0)
    horas_laboratorio = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["codigo"]

    @property
    def horas_semanales(self):
        return self.horas_teoria + self.horas_practica + self.horas_laboratorio

    def __str__(self):
        return f"{self.codigo} – {self.nombre}"


class PlanEstudio(models.Model):
    carrera = models.ForeignKey(Carrera, on_delete=models.PROTECT, related_name="planes")
    codigo = models.CharField(max_length=20, unique=True)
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

    def __str__(self):
        return f"{self.nombre} ({self.hora_inicio:%H:%M}–{self.hora_fin:%H:%M})"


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
