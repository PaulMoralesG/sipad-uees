"""Utilidades de validación de choques (base para HU11)."""


def se_solapan(dia_a, inicio_a, fin_a, dia_b, inicio_b, fin_b):
    """Devuelve True si dos franjas del mismo día se superponen.

    Las franjas son intervalos [inicio, fin): una clase que termina a las 09:00
    no choca con otra que empieza a las 09:00.
    """
    return dia_a == dia_b and inicio_a < fin_b and inicio_b < fin_a


# TODO (Carlos Cabrera – SIPAD-33): detectar choques de docente, aula y paralelo
# recorriendo las AsignacionHorario de un Horario y devolver la lista de conflictos.
