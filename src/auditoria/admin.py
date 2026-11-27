"""Panel de administración: 
CRUD básico de la bitácora de auditoría (HU19, RF16). Responsable: Christian Cela.
Se implementa un panel de administración para la bitácora de auditoría, que permite visualizar
las pantallas propias)."""
from django.contrib import admin
from .models import Auditoria

@admin.register(Auditoria)
class AuditoriaAdmin(admin.ModelAdmin):
    """Configuración de administración de la bitácora de auditoría."""

    list_display = ("fecha_hora", "usuario", "accion", "entidad")
    list_filter = ("accion", "entidad")
    readonly_fields = ("fecha_hora", "usuario", "accion", "entidad", "detalle")

    def has_change_permission(self, request, obj=None):
        return False  # La bitácora no puede ser editada por ningún rol (HU19)
