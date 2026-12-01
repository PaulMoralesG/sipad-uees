"""Horarios y asignaciones (HU10–HU13, HU16).

Motor de generación y validación de choques: Wilson Muñoz (horarios/motor/).
Vistas de calendario, aprobación y publicación: Steven Montenegro.

"""
import json

from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q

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
    resultado_generacion = models.JSONField(null=True, blank=True, editable=False)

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


class ReglaAsignacion(models.Model):
    """Regla configurable del generador de horarios (SIPAD-51, RF17 / HU16).

    Permite ajustar parámetros como el máximo de horas continuas o la pausa mínima
    sin tocar el código. El motor busca cada regla activa por su ``codigo``.

    Alcance y precedencia:
      ``periodo`` y ``carrera`` vacíos (``None``) indican que la regla es general
      ("aplica a todos"). Cuando existen varias reglas activas con el mismo
      ``codigo`` aplicables al contexto, prevalece la más específica según el
      siguiente orden de precedencia (de mayor a menor prioridad):
        1. Carrera + Período específicos (``carrera != None`` y ``periodo != None``)
        2. Solo Carrera (``carrera != None`` y ``periodo == None``)
        3. Solo Período (``carrera == None`` y ``periodo != None``)
        4. General / Global (``carrera == None`` y ``periodo == None``)

    Formato de ``valor`` según ``tipo_valor``:
      ENTERO   -> "4"
      BOOLEANO -> "true" o "false"
      TEXTO    -> cualquier texto
      LISTA    -> arreglo JSON, por ejemplo ["LUNES", "MARTES"]
    """

    TIPOS = [("PRIORIDAD", "Prioridad"), ("RESTRICCION", "Restricción")]
    TIPOS_VALOR = [("ENTERO", "Entero"), ("BOOLEANO", "Booleano"), ("TEXTO", "Texto"), ("LISTA", "Lista")]
    PRIORIDADES = [("Alta", "Alta"), ("Media", "Media"), ("Baja", "Baja")]

    codigo = models.CharField(max_length=60)
    nombre = models.CharField(max_length=150)
    tipo = models.CharField(max_length=20, choices=TIPOS)
    prioridad = models.CharField(
        max_length=10, choices=PRIORIDADES, default="Media", blank=True,
        help_text="Peso de la regla en el generador: Alta, Media o Baja.",
    )
    periodo = models.ForeignKey(
        PeriodoAcademico, on_delete=models.CASCADE, null=True, blank=True, related_name="reglas_asignacion"
    )
    carrera = models.ForeignKey(
        Carrera, on_delete=models.CASCADE, null=True, blank=True, related_name="reglas_asignacion"
    )
    tipo_valor = models.CharField(max_length=10, choices=TIPOS_VALOR)
    valor = models.TextField()
    unidad = models.CharField(max_length=30, blank=True, help_text="Por ejemplo: horas académicas, minutos.")
    descripcion = models.TextField(blank=True)
    activa = models.BooleanField(default=True)

    class Meta:
        verbose_name = "regla de asignación"
        verbose_name_plural = "reglas de asignación"
        ordering = ["codigo", "periodo", "carrera"]
        # En PostgreSQL los NULL no se consideran iguales, por eso la unicidad se
        # declara una vez por cada combinación de período/carrera vacíos o no.
        constraints = [
            models.UniqueConstraint(
                fields=["codigo", "periodo", "carrera"],
                condition=Q(periodo__isnull=False, carrera__isnull=False),
                name="uq_regla_codigo_periodo_carrera",
            ),
            models.UniqueConstraint(
                fields=["codigo", "periodo"],
                condition=Q(periodo__isnull=False, carrera__isnull=True),
                name="uq_regla_codigo_periodo",
            ),
            models.UniqueConstraint(
                fields=["codigo", "carrera"],
                condition=Q(periodo__isnull=True, carrera__isnull=False),
                name="uq_regla_codigo_carrera",
            ),
            models.UniqueConstraint(
                fields=["codigo"],
                condition=Q(periodo__isnull=True, carrera__isnull=True),
                name="uq_regla_codigo_general",
            ),
            models.CheckConstraint(
                condition=Q(tipo__in=["PRIORIDAD", "RESTRICCION"]), name="ck_regla_tipo"
            ),
            models.CheckConstraint(
                condition=Q(tipo_valor__in=["ENTERO", "BOOLEANO", "TEXTO", "LISTA"]), name="ck_regla_tipo_valor"
            ),
        ]

    @property
    def valor_tipado(self):
        """Devuelve ``valor`` convertido según ``tipo_valor``. Lanza ValueError si no coincide."""
        if self.tipo_valor == "ENTERO":
            return int(self.valor)
        if self.tipo_valor == "BOOLEANO":
            texto = self.valor.strip().lower()
            if texto not in ("true", "false"):
                raise ValueError("Un valor booleano debe ser 'true' o 'false'.")
            return texto == "true"
        if self.tipo_valor == "LISTA":
            datos = json.loads(self.valor)
            if not isinstance(datos, list):
                raise ValueError("Una lista debe ser un arreglo JSON.")
            return datos
        return self.valor

    def validar_valor(self):
        minimos_motor = {"MAX_HORAS_CONTINUAS": 1, "DURACION_HORA_ACADEMICA": 1, "PAUSA_MINIMA": 0}
        minimo = minimos_motor.get(self.codigo.strip().upper())
        if minimo is not None and self.tipo_valor != "ENTERO":
            raise ValidationError({"tipo_valor": "Este código requiere un valor de tipo Entero."})
        try:
            valor = self.valor_tipado
        except (TypeError, ValueError) as error:
            raise ValidationError({"valor": f"Valor no válido para el tipo {self.tipo_valor}: {error}"}) from error
        if minimo is not None and valor < minimo:
            raise ValidationError({"valor": f"El valor debe ser mayor o igual a {minimo}."})
        return valor

    def clean(self):
        if self.tipo_valor:
            self.validar_valor()

    def __str__(self):
        alcance = []
        if self.periodo_id:
            alcance.append(str(self.periodo))
        if self.carrera_id:
            alcance.append(str(self.carrera))
        return f"{self.codigo} = {self.valor}" + (f" ({' · '.join(alcance)})" if alcance else " (general)")
