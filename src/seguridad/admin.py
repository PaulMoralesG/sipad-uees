from django.contrib import admin

from .models import CarreraAsignada


@admin.register(CarreraAsignada)
class CarreraAsignadaAdmin(admin.ModelAdmin):
    list_display = ("usuario", "carrera")
    list_filter = ("carrera",)
    search_fields = ("usuario__username", "usuario__email", "carrera__nombre", "carrera__codigo")
    autocomplete_fields = ("usuario", "carrera")
