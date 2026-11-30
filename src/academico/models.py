"""Datos base de SIPAD: estructura institucional, oferta académica, docentes y recursos.
Responsable del módulo: Cristian Mejía (pantallas HU03, HU06, HU08).
Modelos de datos: Alejandro Salgado (Arquitectura y BD).
"""
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import Q


# ---------- Estructura institucional (HU03) ----------
class Institucion(models.Model):
    """Representa una institución educativa dentro del sistema."""

    nombre = models.CharField(max_length=150)
    ruc = models.CharField(max_length=13, unique=True, blank=True, null=True)
    direccion = models.CharField(max_length=200, blank=True)
    objects = models.Manager()
    class Meta:  # pylint: disable=too-few-public-methods
        """Configuración del modelo Institucion."""
        verbose_name = "institución"
        verbose_name_plural = "instituciones"

    def __str__(self):
        return str(self.nombre)


class Facultad(models.Model):
    """Representa una facultad dentro de una institución educativa."""
    institucion = models.ForeignKey(Institucion, 
                                    on_delete=models.PROTECT, 
                                    related_name="facultades")
    codigo = models.CharField(max_length=20, unique=True)
    nombre = models.CharField(max_length=150)
    objects = models.Manager()
    class Meta:  # pylint: disable=too-few-public-methods
        """Configuración del modelo Facultad."""
        verbose_name = "facultad"
        verbose_name_plural = "facultades"
        ordering = ["nombre"]

    def __str__(self):
        return str(self.nombre)


class Departamento(models.Model):  # pylint: disable=too-few-public-methods
    """Representa un departamento académico dentro de una facultad."""

    facultad = models.ForeignKey(Facultad, on_delete=models.PROTECT, related_name="departamentos")
    nombre = models.CharField(max_length=150)

    def __str__(self):
        return str(self.nombre)


class Carrera(models.Model):
    """Representa una carrera académica de una facultad."""
    MODALIDADES = [("Presencial", "Presencial"), ("Online", "Online"), ("Híbrida", "Híbrida")]
    facultad = models.ForeignKey(Facultad, on_delete=models.PROTECT, related_name="carreras")
    codigo = models.CharField(max_length=20, unique=True)
    nombre = models.CharField(max_length=150)
    modalidad = models.CharField(max_length=30, choices=MODALIDADES, default="Presencial")
    objects = models.Manager()

    class Meta:  # pylint: disable=too-few-public-methods
        """Configuración del modelo Carrera."""
        ordering = ["nombre"]

    def __str__(self):
        return str(self.nombre)


class Campus(models.Model):
    """Representa un campus o sede de una institución académica."""
    institucion = models.ForeignKey(Institucion, on_delete=models.PROTECT, related_name="campus")
    nombre = models.CharField(max_length=100)
    ciudad = models.CharField(max_length=80, blank=True)
    objects = models.Manager()
    class Meta:  # pylint: disable=too-few-public-methods
        """Configuración del modelo Campus."""
        verbose_name_plural = "campus"

    def __str__(self):
        return str(self.nombre)


# ---------- Oferta académica (HU04, HU05) ----------
class Curso(models.Model):
    """Representa un curso y su distribución de horas académicas."""
    codigo = models.CharField(max_length=25, unique=True)
    nombre = models.CharField(max_length=150)
    creditos = models.PositiveSmallIntegerField(validators=[MinValueValidator(1)], default=3)
    horas_teoria = models.PositiveSmallIntegerField(default=0, verbose_name="Horas de teoría")
    horas_practica = models.PositiveSmallIntegerField(default=0, verbose_name="Horas de práctica")
    horas_laboratorio = models.PositiveSmallIntegerField(default=0, 
                                                         verbose_name="Horas de laboratorio")
    activo = models.BooleanField(default=True)
    objects = models.Manager()

    class Meta:  # pylint: disable=too-few-public-methods
        """Configuración del modelo Curso."""

        verbose_name = "curso"
        verbose_name_plural = "cursos"
        ordering = ["codigo"]
        constraints = [
            models.CheckConstraint(
                condition=Q(horas_teoria__gt=0) 
                | Q(horas_practica__gt=0) 
                | Q(horas_laboratorio__gt=0),
                name="ck_curso_horas_positivas",
            )
        ]

    @property
    def total_horas(self):
        """Devuelve el total de horas asignadas al curso."""
        return self.horas_teoria + self.horas_practica + self.horas_laboratorio

    @property
    def horas_semanales(self):
        """Devuelve la suma de las horas semanales del curso."""
        return self.horas_teoria + self.horas_practica + self.horas_laboratorio

    def clean(self):
        if self.codigo:
            self.codigo = self.codigo.strip().upper()
            qs = Curso.objects.filter(codigo__iexact=self.codigo)
            if self.pk:
                qs = qs.exclude(pk=self.pk)
            if qs.exists():
                raise ValidationError(
                    {"codigo": f"Ya existe un curso con el código '{self.codigo}'."})

        if ((self.horas_teoria or 0)
           + (self.horas_practica or 0)
           + (self.horas_laboratorio or 0)) <= 0:
            raise ValidationError(
                "El curso debe tener al menos 1 hora asignada entre teoría, práctica o laboratorio."
            )

    def __str__(self):
        return f"{self.codigo} - {self.nombre}"



class PlanEstudio(models.Model):
    """Representa el plan de estudio asociado a una carrera."""
    carrera = models.ForeignKey(Carrera, on_delete=models.PROTECT, related_name="planes_estudio")
    codigo = models.CharField(max_length=25, unique=True)
    nombre = models.CharField(max_length=150)
    anio_vigencia = models.PositiveSmallIntegerField(default=2026)
    activo = models.BooleanField(default=True)
    objects = models.Manager()
    cursos = models.ManyToManyField(
        "Curso",
        through="PlanEstudioCurso",
        related_name="planes_estudio",
        blank=True,
    )

    class Meta:
        """Configuración del modelo PlanEstudio."""
        verbose_name = "plan de estudio"
        verbose_name_plural = "planes de estudio"
        ordering = ["-anio_vigencia", "codigo"]

    def clean(self):
        if self.codigo:
            self.codigo = self.codigo.strip().upper()
            qs = PlanEstudio.objects.filter(codigo__iexact=self.codigo)
            if self.pk:
                qs = qs.exclude(pk=self.pk)
            if qs.exists():
                raise ValidationError({"codigo":
                                       f"Ya existe un plan de estudio con "
                                       f"el código '{self.codigo}'."})

    def __str__(self):
        return f"{self.codigo} - {self.nombre} ({self.carrera.codigo})"  # pylint: disable=no-member

class PlanEstudioCurso(models.Model):
    """Relación entre un plan de estudio y los cursos que lo conforman."""

    plan_estudio = models.ForeignKey(
        PlanEstudio, 
        on_delete=models.CASCADE, 
        related_name="detalle_cursos")
    curso = models.ForeignKey(Curso, on_delete=models.PROTECT, related_name="asignaciones_plan")
    nivel = models.PositiveSmallIntegerField(
        default=1,
        validators=[MinValueValidator(1)],
        help_text="Semestre o nivel en la malla")
    obligatorio = models.BooleanField(default=True)
    objects = models.Manager()
    class Meta:  # pylint: disable=too-few-public-methods
        """Configuración del modelo PlanEstudioCurso."""
        verbose_name = "curso en plan de estudio"
        verbose_name_plural = "cursos en planes de estudio"
        ordering = ["nivel", "curso__codigo"]
        constraints = [
            models.UniqueConstraint(
                fields=["plan_estudio", "curso"],
                name="uq_plan_estudio_curso",
            )
        ]

    def __str__(self):
        return f"{self.plan_estudio.codigo} · Nivel {self.nivel} · {self.curso.codigo}"  # pylint: disable=no-member


class Jornada(models.Model):
    """Representa una jornada académica y su intervalo horario."""

    nombre = models.CharField(max_length=40)
    hora_inicio = models.TimeField()
    hora_fin = models.TimeField()

    def clean(self):
        if self.hora_inicio and self.hora_fin and self.hora_inicio >= self.hora_fin:
            raise ValidationError("La hora de inicio debe ser menor que la hora de fin.")

    def __str__(self):
        return f"{self.nombre} ({self.hora_inicio:%H:%M}–{self.hora_fin:%H:%M})"


class PeriodoAcademico(models.Model):
    """Representa un período académico y su estado dentro del calendario."""

    ESTADOS = [("Planificación", "Planificación"), ("En curso", "En curso"), ("Cerrado", "Cerrado")]
    codigo = models.CharField(max_length=20, unique=True)
    fecha_inicio = models.DateField()
    fecha_fin = models.DateField()
    fecha_limite_disponibilidad = models.DateField(blank=True, null=True)
    estado = models.CharField(max_length=20, choices=ESTADOS, default="Planificación")

    class Meta:  # pylint: disable=too-few-public-methods
        """Configuración del modelo para nombres y ordenamiento en español."""

        verbose_name = "período académico"
        verbose_name_plural = "períodos académicos"
        ordering = ["-fecha_inicio"]

    def clean(self):
        if self.fecha_inicio and self.fecha_fin and self.fecha_inicio >= self.fecha_fin:
            raise ValidationError("La fecha de inicio debe ser anterior a la fecha de fin.")

    def __str__(self):
        return str(self.codigo)


# ---------- Docentes (HU06) ----------
class Docente(models.Model):
    """Representa a un docente y su disponibilidad dentro de la institución."""

    departamento = models.ForeignKey(
        Departamento, 
        on_delete=models.PROTECT, 
        related_name="docentes")
    cedula = models.CharField(max_length=10, unique=True)
    nombres = models.CharField(max_length=150)
    email = models.EmailField(unique=True)
    tipo_contrato = models.CharField(max_length=30)
    carga_maxima = models.PositiveSmallIntegerField(
        help_text="Horas semanales",
        validators=[MinValueValidator(1)])
    campus = models.ManyToManyField(Campus, related_name="docentes", blank=True)
    cursos = models.ManyToManyField(
        Curso, 
        through="DocenteCurso",
        related_name="docentes",
        blank=True)

    class Meta:  # pylint: disable=too-few-public-methods
        """Configura el orden predeterminado de los docentes."""

        ordering = ["nombres"]

    def __str__(self):
        return str(self.nombres)


class DocenteCurso(models.Model):
    """Relaciona un docente con un curso habilitado y su prioridad."""
    docente = models.ForeignKey(Docente, on_delete=models.CASCADE)
    curso = models.ForeignKey(Curso, on_delete=models.CASCADE)
    prioridad = models.PositiveSmallIntegerField(default=1)

    class Meta:  # pylint: disable=missing-class-docstring,too-few-public-methods
        """Configura los metadatos del curso habilitado."""
        unique_together = ("docente", "curso")
        verbose_name = "curso habilitado"
        verbose_name_plural = "cursos habilitados"


class DocenteValorHora(models.Model):
    """Almacena el valor por hora y la evaluación del docente por período."""
    docente = models.ForeignKey(Docente, on_delete=models.CASCADE, related_name="valores_hora")
    periodo = models.ForeignKey(PeriodoAcademico, on_delete=models.CASCADE)
    valor_hora = models.DecimalField(max_digits=8, decimal_places=2)
    evaluacion = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)

    class Meta:  # pylint: disable=missing-class-docstring,too-few-public-methods
        """Configura los metadatos del valor hora del docente."""
        unique_together = ("docente", "periodo")
        verbose_name = "valor hora del docente"
        verbose_name_plural = "valores hora de docentes"


# ---------- Recursos físicos (HU08) ----------
class TipoUso(models.Model):
    """Define un tipo de uso para los recursos físicos."""
    nombre = models.CharField(max_length=60, unique=True)

    class Meta:  # pylint: disable=missing-class-docstring,too-few-public-methods
        """Configura los metadatos del tipo de uso."""
        verbose_name = "tipo de uso"
        verbose_name_plural = "tipos de uso"

    def __str__(self):
        return str(self.nombre)


class Recurso(models.Model):
    """Representa un recurso físico disponible en un campus."""
    campus = models.ForeignKey(Campus, on_delete=models.PROTECT, related_name="recursos")
    codigo = models.CharField(max_length=20)
    capacidad = models.PositiveSmallIntegerField(validators=[MinValueValidator(1)])
    tipos_uso = models.ManyToManyField(TipoUso, related_name="recursos")

    class Meta:  # pylint: disable=missing-class-docstring,too-few-public-methods
        """Configura los metadatos del recurso físico."""
        unique_together = ("campus", "codigo")
        verbose_name = "recurso físico"
        verbose_name_plural = "recursos físicos"

    def __str__(self):
        return f"{self.codigo} – {self.campus} ({self.capacidad})"
