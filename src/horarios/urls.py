"""Rutas del módulo de horarios (HU10 / SIPAD-32 y HU11 / SIPAD-33)."""
from django.urls import path

from . import views

app_name = "horarios"

urlpatterns = [
    path("", views.generar_propuesta_view, name="index"),
    path("generar/", views.generar_propuesta_view, name="generar"),
    path("<int:horario_id>/calendario/", views.calendario_horario_view, name="calendario"),
    path("<int:horario_id>/enviar-revision/", views.enviar_revision_view, name="enviar_revision"),
]
