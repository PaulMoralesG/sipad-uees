"""Rutas principales de SIPAD."""
from django.contrib import admin
from django.urls import include, path

admin.site.site_header = "SIPAD – Administración"
admin.site.site_title = "SIPAD"
admin.site.index_title = "Datos base y configuración"

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("seguridad.urls")),
    path("academico/", include("academico.urls")),
    path("disponibilidad/", include("disponibilidad.urls")),
    path("demanda/", include("demanda.urls")),
    path("horarios/", include("horarios.urls")),
    path("api/", include("horarios.api_urls")),
]
