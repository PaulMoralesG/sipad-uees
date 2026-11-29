"""Grilla semanal de disponibilidad (SIPAD-94, HU07): bloques de 2 horas, lunes a sábado.

Una franja es "de grilla" cuando empieza y termina en límites de bloque. Las demás
(creadas con el formulario de franja) se conservan y bloquean las casillas que pisan.
"""
from datetime import date, datetime, time, timedelta

from .models import DIAS, DisponibilidadDocente

BLOQUES = [(time(h), time(h + 2)) for h in range(7, 21, 2)]
DIAS_GRILLA = DIAS[:6]
HORAS_POR_BLOQUE = 2


def duracion(franja):
    return datetime.combine(date.min, franja.hora_fin) - datetime.combine(date.min, franja.hora_inicio)


def leer_grilla(franjas):
    """Separa las franjas en las que la grilla puede editar y las de otro horario."""
    inicios = {inicio for inicio, _ in BLOQUES}
    finales = {fin for _, fin in BLOQUES}
    dias = {numero for numero, _ in DIAS_GRILLA}
    marcadas, de_grilla, otras, bloqueadas = set(), [], [], set()
    for franja in franjas:
        celdas = {
            (franja.dia_semana, i)
            for i, (inicio, fin) in enumerate(BLOQUES)
            if inicio < franja.hora_fin and fin > franja.hora_inicio
        }
        if franja.dia_semana in dias and franja.hora_inicio in inicios and franja.hora_fin in finales:
            marcadas |= celdas
            de_grilla.append((franja, celdas))
        else:
            otras.append(franja)
            bloqueadas |= celdas
    return {
        "marcadas": marcadas,
        "de_grilla": de_grilla,
        "otras": otras,
        "bloqueadas": bloqueadas,
        "duracion_otras": sum((duracion(f) for f in otras), timedelta()),
    }


def interpretar_celdas(valores):
    """Convierte los valores del formulario o devuelve None si alguno no existe."""
    validas = {f"{dia}-{i}": (dia, i) for dia, _ in DIAS_GRILLA for i in range(len(BLOQUES))}
    try:
        return {validas[v] for v in valores}
    except KeyError:
        return None


def guardar_grilla(docente, periodo, seleccion):
    """Guarda la selección. Devuelve (guardado, mensaje de error)."""
    franjas = DisponibilidadDocente.objects.filter(docente=docente, periodo=periodo)
    actual = leer_grilla(franjas)
    seleccion = seleccion - actual["bloqueadas"]
    total = timedelta(hours=len(seleccion) * HORAS_POR_BLOQUE) + actual["duracion_otras"]
    if total > timedelta(hours=docente.carga_maxima):
        return False, (
            f"Superaste tu carga máxima semanal de {docente.carga_maxima} horas "
            f"(marcadas: {total.total_seconds() / 3600:g}). Quita algunas franjas para guardar."
        )

    cubiertas = set()
    for franja, celdas in actual["de_grilla"]:
        if celdas <= seleccion:
            cubiertas |= celdas
        else:
            franja.delete()
    DisponibilidadDocente.objects.bulk_create(
        DisponibilidadDocente(
            docente=docente, periodo=periodo, dia_semana=dia,
            hora_inicio=BLOQUES[i][0], hora_fin=BLOQUES[i][1],
        )
        for dia, i in sorted(seleccion - cubiertas)
    )
    return True, ""
