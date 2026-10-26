from django.contrib import admin

from .models import AsignacionHorario, Horario


class AsignacionInline(admin.TabularInline):
    model = AsignacionHorario
    extra = 0


@admin.register(Horario)
class HorarioAdmin(admin.ModelAdmin):
    list_display = ("carrera", "periodo", "version", "estado")
    list_filter = ("periodo", "estado", "carrera")
    inlines = [AsignacionInline]
