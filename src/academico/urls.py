from django.urls import path
from . import catalogo_campus
from . import catalogo_docente
from . import catalogo_jornada
from . import catalogo_periodo, views
from . import catalogo_recurso

app_name = "academico"

urlpatterns = [
    # HU03 - Estructura Institucional
    path("estructura/", views.estructura_index, name="estructura_index"),
    path("estructura/campus/nuevo/", views.campus_crear, name="campus_crear"),
    path("estructura/campus/<int:pk>/editar/", views.campus_editar, name="campus_editar"),
    path("estructura/campus/<int:pk>/eliminar/", views.campus_eliminar, name="campus_eliminar"),
    path("estructura/facultades/nueva/", views.facultad_crear, name="facultad_crear"),
    path("estructura/facultades/<int:pk>/editar/", views.facultad_editar, name="facultad_editar"),
    path("estructura/facultades/<int:pk>/eliminar/", views.facultad_eliminar, name="facultad_eliminar"),
    path("estructura/carreras/nueva/", views.carrera_crear, name="carrera_crear"),
    path("estructura/carreras/<int:pk>/editar/", views.carrera_editar, name="carrera_editar"),
    path("estructura/carreras/<int:pk>/eliminar/", views.carrera_eliminar, name="carrera_eliminar"),

    # HU04 - Planes de Estudio y Cursos
    path("oferta/", views.oferta_index, name="oferta_index"),
    path("oferta/planes/nuevo/", views.plan_crear, name="plan_crear"),
    path("oferta/planes/<int:pk>/", views.plan_detalle, name="plan_detail"),
    path("oferta/planes/<int:plan_pk>/desvincular/<int:detalle_pk>/", views.plan_desvincular_curso,
         name="plan_desvincular_curso"),
    path("oferta/planes/<int:pk>/editar/", views.plan_editar, name="plan_editar"),
    path("oferta/planes/<int:pk>/eliminar/", views.plan_eliminar, name="plan_eliminar"),
    path("oferta/cursos/nuevo/", views.curso_crear, name="curso_crear"),
    path("oferta/cursos/<int:pk>/editar/", views.curso_editar, name="curso_editar"),
    path("oferta/cursos/<int:pk>/eliminar/", views.curso_eliminar, name="curso_eliminar"),
    path("aulas/", catalogo_recurso.recurso_lista, name="recurso_lista"),
    path("aulas/nuevo/", catalogo_recurso.recurso_crear, name="recurso_crear"),
    path("aulas/<int:pk>/editar/", catalogo_recurso.recurso_editar, name="recurso_editar"),
    path("aulas/<int:pk>/eliminar/", catalogo_recurso.recurso_eliminar, name="recurso_eliminar"),
    path("tipos-uso/nuevo/", catalogo_recurso.tipo_uso_crear, name="tipo_uso_crear"),
    path("periodos/", catalogo_periodo.periodo_lista, name="periodo_lista"),
    path("periodos/nuevo/", catalogo_periodo.periodo_crear, name="periodo_crear"),
    path("periodos/<int:pk>/editar/", catalogo_periodo.periodo_editar, name="periodo_editar"),
    path("docentes/", catalogo_docente.docente_lista, name="docente_lista"),
    path("docentes/nuevo/", catalogo_docente.docente_crear, name="docente_crear"),
    path("docentes/<int:pk>/editar/", catalogo_docente.docente_editar, name="docente_editar"),
    path("docentes/<int:pk>/campus/", catalogo_campus.docente_campus, name="docente_campus"),
    path("docentes/<int:pk>/eliminar/", catalogo_docente.docente_eliminar, name="docente_eliminar"),
    path("jornadas/", catalogo_jornada.jornada_lista, name="jornada_lista"),
    path("jornadas/nueva/", catalogo_jornada.jornada_crear, name="jornada_crear"),
    path("jornadas/<int:pk>/editar/", catalogo_jornada.jornada_editar, name="jornada_editar"),
    path("jornadas/<int:jornada_pk>/franjas/nueva/", catalogo_jornada.franja_crear, name="franja_crear"),
    path("franjas/nueva/", catalogo_jornada.franja_crear, name="franja_nueva"),
    path("franjas/<int:pk>/editar/", catalogo_jornada.franja_editar, name="franja_editar"),
    path("franjas/<int:pk>/eliminar/", catalogo_jornada.franja_eliminar, name="franja_eliminar"),
]
