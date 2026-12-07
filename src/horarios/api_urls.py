from django.urls import path

from .api_consulta import horario_publicado
from . import api
from . import api_flujo

urlpatterns = [
    path("horarios/<int:pk>/enviar-revision/", api_flujo.enviar_revision, name="horario_enviar_revision"),
    path("horarios/<int:pk>/aprobar/", api_flujo.aprobar, name="horario_aprobar"),
    path("horarios/<int:pk>/rechazar/", api_flujo.rechazar, name="horario_rechazar"),
    path("horarios/<int:pk>/publicar/", api_flujo.publicar, name="horario_publicar"),
    path("horarios/<int:pk>/nueva-version/", api_flujo.nueva_version, name="horario_nueva_version"),
    path("reglas/", api.regla_lista, name="regla_lista"),
    path("reglas/vigente/", api.regla_vigente, name="regla_vigente"),
    path("reglas/<int:pk>/", api.regla_detalle, name="regla_detalle"),
    path("reglas/<int:pk>/modificar/", api.regla_modificar, name="regla_modificar"),
    path("horarios/publicado/", horario_publicado, name="horario_publicado"),
]
