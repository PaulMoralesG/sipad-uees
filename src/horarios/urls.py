"""Rutas del módulo de horarios (HU10 / SIPAD-32)."""
from django.urls import path

from . import views

app_name = "horarios"

urlpatterns = [
    path("", views.generar_propuesta_view, name="index"),
    path("generar/", views.generar_propuesta_view, name="generar"),
]
