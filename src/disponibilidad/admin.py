from django.contrib import admin

from .models import DisponibilidadDocente


@admin.register(DisponibilidadDocente)
class DisponibilidadDocenteAdmin(admin.ModelAdmin):
    list_display = ("docente", "periodo", "dia_semana", "hora_inicio", "hora_fin")
    list_filter = ("periodo", "dia_semana")
    search_fields = ("docente__nombres",)
