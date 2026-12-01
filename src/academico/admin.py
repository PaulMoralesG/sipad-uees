"""Panel de administración: CRUD básico de datos base (respaldo/plan B mientras se construyen las pantallas propias)."""
from django.contrib import admin

from . import models


class PlanEstudioCursoInline(admin.TabularInline):
    model = models.PlanEstudioCurso
    extra = 1


class CursoTipoUsoInline(admin.TabularInline):
    model = models.CursoTipoUso
    extra = 1


class DocenteCursoInline(admin.TabularInline):
    model = models.DocenteCurso
    extra = 1


class DocenteValorHoraInline(admin.TabularInline):
    model = models.DocenteValorHora
    extra = 0


@admin.register(models.Institucion)
class InstitucionAdmin(admin.ModelAdmin):
    list_display = ("nombre", "ruc")


@admin.register(models.Facultad)
class FacultadAdmin(admin.ModelAdmin):
    list_display = ("codigo", "nombre", "institucion")
    search_fields = ("codigo", "nombre")


@admin.register(models.Departamento)
class DepartamentoAdmin(admin.ModelAdmin):
    list_display = ("nombre", "facultad")
    list_filter = ("facultad",)


@admin.register(models.Carrera)
class CarreraAdmin(admin.ModelAdmin):
    list_display = ("codigo", "nombre", "facultad", "modalidad")
    list_filter = ("facultad", "modalidad")
    search_fields = ("codigo", "nombre")


@admin.register(models.Campus)
class CampusAdmin(admin.ModelAdmin):
    list_display = ("codigo", "nombre", "ciudad", "institucion")
    search_fields = ("codigo", "nombre", "ciudad")


@admin.register(models.Curso)
class CursoAdmin(admin.ModelAdmin):
    list_display = ("codigo", "nombre", "creditos", "horas_teoria", "horas_practica", "horas_laboratorio", "activo")
    list_filter = ("activo",)
    search_fields = ("codigo", "nombre")
    inlines = [CursoTipoUsoInline]


@admin.register(models.PlanEstudio)
class PlanEstudioAdmin(admin.ModelAdmin):
    list_display = ("codigo", "nombre", "carrera", "anio_vigencia", "estado")
    list_filter = ("carrera", "estado")
    search_fields = ("codigo", "nombre")
    inlines = [PlanEstudioCursoInline]


class FranjaInline(admin.TabularInline):
    model = models.Franja
    extra = 1


@admin.register(models.Jornada)
class JornadaAdmin(admin.ModelAdmin):
    list_display = ("nombre", "hora_inicio", "hora_fin")
    inlines = [FranjaInline]


@admin.register(models.PeriodoAcademico)
class PeriodoAcademicoAdmin(admin.ModelAdmin):
    list_display = ("codigo", "fecha_inicio", "fecha_fin", "fecha_limite_disponibilidad", "estado")
    list_filter = ("estado",)


@admin.register(models.Docente)
class DocenteAdmin(admin.ModelAdmin):
    list_display = ("nombres", "cedula", "email", "departamento", "tipo_contrato", "carga_maxima")
    list_filter = ("departamento", "tipo_contrato", "campus")
    search_fields = ("nombres", "cedula", "email")
    filter_horizontal = ("campus",)
    inlines = [DocenteCursoInline, DocenteValorHoraInline]


@admin.register(models.TipoUso)
class TipoUsoAdmin(admin.ModelAdmin):
    list_display = ("nombre",)


@admin.register(models.Recurso)
class RecursoAdmin(admin.ModelAdmin):
    list_display = ("codigo", "campus", "capacidad")
    list_filter = ("campus", "tipos_uso")
    filter_horizontal = ("tipos_uso",)
