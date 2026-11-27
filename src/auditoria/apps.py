"""SIPAD: apps.py - 
    Configuración de la aplicación de auditoría
"""
from django.apps import AppConfig


class AuditoriaConfig(AppConfig):
    """Configuración de la aplicación de auditoría."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "auditoria"
    verbose_name = "Auditoría"
