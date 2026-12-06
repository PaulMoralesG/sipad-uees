from django.contrib import admin

from .models import AsignacionHorario, Horario, ReglaAsignacion


class AsignacionInline(admin.TabularInline):
    model = AsignacionHorario
    extra = 0


@admin.register(Horario)
class HorarioAdmin(admin.ModelAdmin):
    list_display = ("carrera", "periodo", "version", "estado")
    list_filter = ("periodo", "estado", "carrera")
    inlines = [AsignacionInline]


@admin.register(ReglaAsignacion)
class ReglaAsignacionAdmin(admin.ModelAdmin):
    list_display = ("codigo", "nombre", "tipo", "valor", "unidad", "periodo", "carrera", "activa")
    list_filter = ("tipo", "activa", "periodo", "carrera")
    search_fields = ("codigo", "nombre")
