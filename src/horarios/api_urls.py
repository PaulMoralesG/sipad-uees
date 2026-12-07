from django.urls import path

from .api_consulta import horario_publicado
from . import api

urlpatterns = [
    path("reglas/", api.regla_lista, name="regla_lista"),
    path("reglas/vigente/", api.regla_vigente, name="regla_vigente"),
    path("reglas/<int:pk>/", api.regla_detalle, name="regla_detalle"),
    path("reglas/<int:pk>/modificar/", api.regla_modificar, name="regla_modificar"),
    path("horarios/publicado/", horario_publicado, name="horario_publicado"),
]
