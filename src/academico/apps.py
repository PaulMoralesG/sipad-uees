"""SIPAD: apps.py - 
    Configuración de la aplicación academica
"""
from django.apps import AppConfig

class AcademicoConfig(AppConfig):
    """Configuration for the academic data application."""
    default_auto_field = "django.db.models.BigAutoField"
    name = "academico"
    verbose_name = "Datos académicos"
