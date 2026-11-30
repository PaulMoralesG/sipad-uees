"""Bitácora de auditoría (HU19, RF16). Responsable: Christian Cela."""
from django.conf import settings
from django.db import models


class Auditoria(models.Model):
    """Representa un registro de la bitácora de auditoría."""

    ACCIONES = [
        ("CREAR", "Crear"),
        ("MODIFICAR", "Modificar"),
        ("ELIMINAR", "Eliminar"),
        ("ENVIAR_REVISION", "Enviar a revisión"),
    ]
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True)
    fecha_hora = models.DateTimeField(auto_now_add=True)
    entidad = models.CharField(max_length=60)
    accion = models.CharField(max_length=20, choices=ACCIONES)
    detalle = models.TextField(blank=True)
    objects = models.Manager()

    class Meta:  # pylint: disable=too-few-public-methods
        """Opciones del modelo de registros de auditoría."""

        verbose_name = "registro de auditoría"
        verbose_name_plural = "bitácora de auditoría"
        ordering = ["-fecha_hora"]

    def __str__(self):
        return f"{self.fecha_hora:%Y-%m-%d %H:%M} {self.usuario} {self.accion} {self.entidad}"
