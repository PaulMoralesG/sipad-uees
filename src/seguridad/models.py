"""Modelos de seguridad: bloqueo de cuenta (HU01, SIPAD-62), carreras del director
(SIPAD-127) y ficha del estudiante (HU14, SIPAD-153)."""
from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models


class BloqueoCuenta(models.Model):
    usuario = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="bloqueo_cuenta"
    )
    intentos_fallidos = models.PositiveSmallIntegerField(default=0)
    bloqueado_hasta = models.DateTimeField(blank=True, null=True)

    class Meta:
        verbose_name = "bloqueo de cuenta"
        verbose_name_plural = "bloqueos de cuenta"

    def __str__(self):
        return f"{self.usuario} · intentos {self.intentos_fallidos}"


class CarreraAsignada(models.Model):
    """Carrera sobre la que un Director de carrera puede ver y decidir horarios (SIPAD-127).

    Administración y Coordinación académica no la necesitan: ven todas las carreras.
    """

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="carreras_asignadas"
    )
    carrera = models.ForeignKey(
        "academico.Carrera", on_delete=models.CASCADE, related_name="usuarios_asignados"
    )

    class Meta:
        verbose_name = "carrera asignada"
        verbose_name_plural = "carreras asignadas"
        constraints = [
            models.UniqueConstraint(fields=["usuario", "carrera"], name="uq_carrera_asignada_usuario_carrera"),
        ]

    def __str__(self):
        return f"{self.usuario} · {self.carrera}"


class FichaEstudiante(models.Model):
    """Carrera y nivel de una cuenta con rol Estudiante (HU14 / SIPAD-153).

    Limita la consulta del horario publicado (pantalla Mi horario, PDF, impresión y API)
    a los cursos de ese nivel en los planes de estudio de la carrera. La registra
    Administración desde la pantalla de usuarios.
    """

    usuario = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="ficha_estudiante"
    )
    carrera = models.ForeignKey(
        "academico.Carrera", on_delete=models.CASCADE, related_name="fichas_estudiante"
    )
    nivel = models.PositiveSmallIntegerField(validators=[MinValueValidator(1)])

    class Meta:
        verbose_name = "ficha de estudiante"
        verbose_name_plural = "fichas de estudiante"

    def clean(self):
        if self.carrera_id and self.nivel:
            niveles = niveles_de_carrera(self.carrera_id)
            if self.nivel not in niveles:
                disponibles = ", ".join(str(n) for n in niveles) or "ninguno"
                raise ValidationError({
                    "nivel": f"El nivel {self.nivel} no existe en los planes de estudio de la carrera. "
                             f"Niveles disponibles: {disponibles}."
                })

    def __str__(self):
        return f"{self.usuario} · {self.carrera} · nivel {self.nivel}"


def niveles_de_carrera(carrera_id):
    """Niveles que tienen cursos en algún plan de estudio de la carrera, en orden."""
    from academico.models import PlanEstudioCurso

    return sorted(set(
        PlanEstudioCurso.objects.filter(plan__carrera_id=carrera_id).values_list("nivel", flat=True)
    ))
