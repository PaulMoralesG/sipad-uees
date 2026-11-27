"""Panel de administración: 
CRUD básico de datos base (respaldo/plan B mientras se construyen 
las pantallas propias)."""
from django.contrib import admin
from . import models

class PlanEstudioCursoInline(admin.TabularInline):
    """Inline para administrar los cursos asociados a un plan de estudio."""
    model = models.PlanEstudioCurso
    extra = 1


class DocenteCursoInline(admin.TabularInline):
    """Inline para administrar los cursos asociados a un docente."""

    model = models.DocenteCurso
    extra = 1


class DocenteValorHoraInline(admin.TabularInline):
    """Inline para administrar los valores por hora de un docente."""

    model = models.DocenteValorHora
    extra = 0


@admin.register(models.Institucion)
class InstitucionAdmin(admin.ModelAdmin):
    """Administración de instituciones."""

    list_display = ("nombre", "ruc")


@admin.register(models.Facultad)
class FacultadAdmin(admin.ModelAdmin):
    """Administración de facultades."""

    list_display = ("codigo", "nombre", "institucion")
    search_fields = ("codigo", "nombre")


@admin.register(models.Departamento)
class DepartamentoAdmin(admin.ModelAdmin):
    """Administración de departamentos."""

    list_display = ("nombre", "facultad")
    list_filter = ("facultad",)


@admin.register(models.Carrera)
class CarreraAdmin(admin.ModelAdmin):
    """Administración de carreras."""

    list_display = ("codigo", "nombre", "facultad", "modalidad")
    list_filter = ("facultad", "modalidad")
    search_fields = ("codigo", "nombre")


@admin.register(models.Campus)
class CampusAdmin(admin.ModelAdmin):
    """Administración de campus."""

    list_display = ("nombre", "ciudad", "institucion")


@admin.register(models.Curso)
class CursoAdmin(admin.ModelAdmin):
    """Administración de cursos."""

    list_display = ("codigo", "nombre", "creditos", "horas_teoria", "horas_practica", "horas_laboratorio")
    search_fields = ("codigo", "nombre")


@admin.register(models.PlanEstudio)
class PlanEstudioAdmin(admin.ModelAdmin):
    """Administración de planes de estudio."""

    list_display = ("codigo", "carrera", "anio_vigencia", "activo")
    list_filter = ("carrera", "activo")
    inlines = [PlanEstudioCursoInline]


@admin.register(models.Jornada)
class JornadaAdmin(admin.ModelAdmin):
    """Administración de jornadas académicas."""

    list_display = ("nombre", "hora_inicio", "hora_fin")


@admin.register(models.PeriodoAcademico)
class PeriodoAcademicoAdmin(admin.ModelAdmin):
    """Administración de períodos académicos."""

    list_display = ("codigo", "fecha_inicio", "fecha_fin", "fecha_limite_disponibilidad", "estado")
    list_filter = ("estado",)


@admin.register(models.Docente)
class DocenteAdmin(admin.ModelAdmin):
    """Administración de docentes."""

    list_display = ("nombres", "cedula", "email", "departamento", "tipo_contrato", "carga_maxima")
    list_filter = ("departamento", "tipo_contrato", "campus")
    search_fields = ("nombres", "cedula", "email")
    filter_horizontal = ("campus",)
    inlines = [DocenteCursoInline, DocenteValorHoraInline]


@admin.register(models.TipoUso)
class TipoUsoAdmin(admin.ModelAdmin):
    """Administración de tipos de uso de recursos."""

    list_display = ("nombre",)


@admin.register(models.Recurso)
class RecursoAdmin(admin.ModelAdmin):
    """Administración de recursos."""

    list_display = ("codigo", "campus", "capacidad")
    list_filter = ("campus", "tipos_uso")
    filter_horizontal = ("tipos_uso",)
