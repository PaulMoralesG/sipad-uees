"""Rutas del módulo de horarios (HU10 / SIPAD-32)."""
from django.urls import path

from . import reglas_views, views

app_name = "horarios"

urlpatterns = [
    path("reglas/", reglas_views.reglas_asignacion_view, name="reglas_index"),
    path("reglas/<int:regla_id>/editar/", reglas_views.reglas_asignacion_view, name="regla_editar"),
    path("reglas/<int:regla_id>/toggle/", reglas_views.toggle_regla_asignacion_view, name="regla_toggle"),
    path("", views.generar_propuesta_view, name="index"),
    path("generar/", views.generar_propuesta_view, name="generar"),
]
