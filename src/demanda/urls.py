"""Rutas del módulo de demanda académica (HU09)."""
from django.urls import path

from . import views

app_name = "demanda"

urlpatterns = [
    path("", views.demanda_index, name="index"),
    path("nueva/", views.demanda_crear, name="demanda_crear"),
    path("<int:pk>/editar/", views.demanda_editar, name="demanda_editar"),
    path("<int:pk>/eliminar/", views.demanda_eliminar, name="demanda_eliminar"),
]
