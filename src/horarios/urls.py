"""Rutas del módulo de horarios (HU10 / SIPAD-32, HU11 / SIPAD-33, HU16 / RF17)."""
from django.urls import path

from . import views

app_name = "horarios"

urlpatterns = [
    path("", views.generar_propuesta_view, name="index"),
    path("generar/", views.generar_propuesta_view, name="generar"),
    path("<int:horario_id>/calendario/", views.calendario_horario_view, name="calendario"),
    path("<int:horario_id>/enviar-revision/", views.enviar_revision_view, name="enviar_revision"),
    path("reglas/", views.reglas_asignacion_view, name="reglas"),
    path("reglas/<int:regla_id>/editar/", views.reglas_asignacion_view, name="regla_editar"),
    path("reglas/<int:regla_id>/toggle/", views.toggle_regla_asignacion_view, name="regla_toggle"),
]
