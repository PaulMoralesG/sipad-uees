"""Solapamiento de franjas dentro de una jornada (HU05, SIPAD-79).

Importa ``se_solapan`` desde ``horarios.motor.choques`` y no desde el paquete
``horarios.motor``: ese paquete carga ``reglas`` y, con ello, ``horarios.models``,
que importa ``academico.models``.
"""
from horarios.motor.choques import se_solapan

_MISMO_AMBITO = 0


def franja_solapa_otra(inicio, fin, otra_inicio, otra_fin):
    return se_solapan(_MISMO_AMBITO, inicio, fin, _MISMO_AMBITO, otra_inicio, otra_fin)
