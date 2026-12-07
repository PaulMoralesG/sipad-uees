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
    path("mi-horario/", views.mi_horario_view, name="mi_horario"),
    path("<int:horario_id>/calendario/", views.calendario_horario_view, name="calendario"),
    path("<int:horario_id>/enviar-revision/", views.enviar_revision_view, name="enviar_revision"),
    path("<int:horario_id>/ajuste/", views.ajuste_horario_view, name="ajuste"),
    path("<int:horario_id>/ajuste/probar/", views.ajuste_probar_view, name="ajuste_probar"),
    path("<int:horario_id>/ajuste/mover/", views.ajuste_mover_view, name="ajuste_mover"),
    path("<int:horario_id>/ajuste/deshacer/", views.ajuste_deshacer_view, name="ajuste_deshacer"),
    path("<int:horario_id>/ajuste/guardar/", views.ajuste_guardar_view, name="ajuste_guardar"),
]
