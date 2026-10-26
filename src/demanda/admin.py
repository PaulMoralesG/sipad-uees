from django.contrib import admin

from .models import Demanda, Paralelo


class ParaleloInline(admin.TabularInline):
    model = Paralelo
    extra = 0


@admin.register(Demanda)
class DemandaAdmin(admin.ModelAdmin):
    list_display = ("periodo", "curso", "carrera", "jornada", "campus", "num_paralelos", "cupo")
    list_filter = ("periodo", "carrera", "jornada", "campus")
    inlines = [ParaleloInline]
