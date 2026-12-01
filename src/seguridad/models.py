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
