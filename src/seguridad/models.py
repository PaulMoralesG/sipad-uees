"""Estado de bloqueo por intentos fallidos de inicio de sesión (HU01, SIPAD-62)."""
from django.conf import settings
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
