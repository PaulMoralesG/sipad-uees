from django.urls import path

from . import api, api_consulta

urlpatterns = [
    path("horarios/publicado/", api_consulta.horario_publicado, name="horario_publicado"),
    path("reglas/", api.regla_lista, name="regla_lista"),
    path("reglas/vigente/", api.regla_vigente, name="regla_vigente"),
    path("reglas/<int:pk>/", api.regla_detalle, name="regla_detalle"),
    path("reglas/<int:pk>/modificar/", api.regla_modificar, name="regla_modificar"),
]
