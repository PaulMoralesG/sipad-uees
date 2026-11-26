from django.urls import path
from . import views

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
    path("oferta/planes/<int:pk>/editar/", views.plan_editar, name="plan_editar"),
    path("oferta/planes/<int:pk>/eliminar/", views.plan_eliminar, name="plan_eliminar"),
    path("oferta/cursos/nuevo/", views.curso_crear, name="curso_crear"),
    path("oferta/cursos/<int:pk>/editar/", views.curso_editar, name="curso_editar"),
    path("oferta/cursos/<int:pk>/eliminar/", views.curso_eliminar, name="curso_eliminar"),

    # HU03 UT4 - Validación de códigos y eliminación
    # Facultades
    path("facultades/", views.FacultadListView.as_view(), name="facultad_list"),
    path("facultades/nueva/", views.FacultadCreateView.as_view(), name="facultad_create"),
    path("facultades/<int:pk>/editar/", views.FacultadUpdateView.as_view(), name="facultad_update"),
    path("facultades/<int:pk>/eliminar/", views.FacultadDeleteView.as_view(), name="facultad_delete"),

    # Carreras
    path("carreras/", views.CarreraListView.as_view(), name="carrera_list"),
    path("carreras/nueva/", views.CarreraCreateView.as_view(), name="carrera_create"),
    path("carreras/<int:pk>/editar/", views.CarreraUpdateView.as_view(), name="carrera_update"),
    path("carreras/<int:pk>/eliminar/", views.CarreraDeleteView.as_view(), name="carrera_delete"),

    # Campus
    path("campus/", views.CampusListView.as_view(), name="campus_list"),
    path("campus/nuevo/", views.CampusCreateView.as_view(), name="campus_create"),
    path("campus/<int:pk>/editar/", views.CampusUpdateView.as_view(), name="campus_update"),
    path("campus/<int:pk>/eliminar/", views.CampusDeleteView.as_view(), name="campus_delete"),    
]
