"""Rutas del módulo de horarios (HU10 / SIPAD-32 y HU11 / SIPAD-33)."""
from django.urls import path

from . import reglas_views, views

app_name = "horarios"

urlpatterns = [
    path("reglas/", reglas_views.reglas_asignacion_view, name="reglas_index"),
    path("reglas/<int:regla_id>/editar/", reglas_views.reglas_asignacion_view, name="regla_editar"),
    path("reglas/<int:regla_id>/toggle/", reglas_views.toggle_regla_asignacion_view, name="regla_toggle"),
    path("", views.generar_propuesta_view, name="index"),
    path("generar/", views.generar_propuesta_view, name="generar"),
    path("aprobacion/", views.aprobacion_lista_view, name="aprobacion_lista"),
    path("<int:horario_id>/aprobacion/", views.aprobacion_detalle_view, name="aprobacion_detalle"),
    path("<int:horario_id>/aprobacion/<slug:accion>/", views.aprobacion_accion_view, name="aprobacion_accion"),
    path("<int:horario_id>/calendario/", views.calendario_horario_view, name="calendario"),
    path("<int:horario_id>/enviar-revision/", views.enviar_revision_view, name="enviar_revision"),
]
