"""Motor de generación de horarios (HU10) y validación de choques (HU11).

Responsable: Wilson Muñoz. Rama: feature/SIPAD-32-generar-horario y
feature/SIPAD-33-choques-horario.
"""
from .choques import se_solapan  # noqa: F401
from .generador import (  # noqa: F401
    ParaleloNoAsignado,
    ResultadoGeneracionHorario,
    generar_propuesta_horario,
)
from .reglas import obtener_regla  # noqa: F401
from .validador import ConflictoHorario, validar_choques_bloque  # noqa: F401
