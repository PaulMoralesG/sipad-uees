from django.contrib import admin

from .models import Auditoria


@admin.register(Auditoria)
class AuditoriaAdmin(admin.ModelAdmin):
    list_display = ("fecha_hora", "usuario", "accion", "entidad")
    list_filter = ("accion", "entidad")
    readonly_fields = ("fecha_hora", "usuario", "accion", "entidad", "detalle")

    def has_change_permission(self, request, obj=None):
        return False  # La bitácora no puede ser editada por ningún rol (HU19)
