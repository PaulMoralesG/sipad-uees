"""Modulo URLs."""
from django.urls import path
from . import views

app_name = "academico"  # pylint: disable=invalid-name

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
    path("oferta/planes/<int:pk>/editar/", views.plan_editar, name="plan_editar"),
    path("oferta/planes/<int:pk>/eliminar/", views.plan_eliminar, name="plan_eliminar"),
    path("oferta/cursos/nuevo/", views.curso_crear, name="curso_crear"),
    path("oferta/cursos/<int:pk>/editar/", views.curso_editar, name="curso_editar"),
    path("oferta/cursos/<int:pk>/eliminar/", views.curso_eliminar, name="curso_eliminar"),

    # Planes de estudio
    path("planes/", views.PlanEstudioListView.as_view(), name="plan_list"),
    path("planes/nuevo/", views.PlanEstudioCreateView.as_view(), name="plan_create"),
    path("planes/<int:pk>/", views.PlanEstudioDetailView.as_view(), name="plan_detail"),
    path("planes/<int:pk>/editar/", views.PlanEstudioUpdateView.as_view(), name="plan_update"),
    path(
        "planes/<int:plan_pk>/desvincular/<int:detalle_pk>/",
        views.desvincular_curso_plan,
        name="plan_desvincular_curso",
    ),

    # Cursos
    path("cursos/", views.CursoListView.as_view(), name="curso_list"),
    path("cursos/nuevo/", views.CursoCreateView.as_view(), name="curso_create"),
    path("cursos/<int:pk>/editar/", views.CursoUpdateView.as_view(), name="curso_update"),
    path("cursos/<int:pk>/eliminar/", views.CursoDeleteView.as_view(), name="curso_delete"),
]
