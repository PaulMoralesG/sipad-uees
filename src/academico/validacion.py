"""Solapamiento de franjas dentro de una jornada (HU05, SIPAD-79)."""

_MISMO_AMBITO = 0


def franja_solapa_otra(inicio, fin, otra_inicio, otra_fin):
    # Importación diferida: la detección de choques carga ``horarios.models``,
    # que a su vez importa ``academico.models``.
    from horarios.motor.choques import se_solapan

    return se_solapan(_MISMO_AMBITO, inicio, fin, _MISMO_AMBITO, otra_inicio, otra_fin)
