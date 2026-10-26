"""Motor de generación de horarios (HU10) y validación de choques (HU11).

Responsable: Carlos Cabrera. Rama sugerida: feature/SIPAD-32-generar-horario y
feature/SIPAD-33-choques-horario.

Este paquete solo trae la función base de solapamiento para que el equipo parta
de algo probado; la lógica completa la implementa el responsable.
"""
from .choques import se_solapan  # noqa: F401
