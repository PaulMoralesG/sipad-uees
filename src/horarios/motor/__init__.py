"""Motor de generación de horarios (HU10) y validación de choques (HU11).

Responsable: Wilson Muñoz. Rama sugerida: feature/SIPAD-32-generar-horario y
feature/SIPAD-33-choques-horario.

Este paquete solo trae la función base de solapamiento para que el equipo parta
de algo probado; la lógica completa la implementa el responsable.

``reglas`` se carga al usarla. Importarla aquí junto con ``choques`` crea un
ciclo: academico.models -> choques -> este paquete -> reglas -> horarios.models
-> academico.models.
"""
from .choques import se_solapan  # noqa: F401


def __getattr__(name):
    if name in ("obtener_regla", "seleccionar_regla"):
        from . import reglas

        valor = getattr(reglas, name)
        globals()[name] = valor
        return valor
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
