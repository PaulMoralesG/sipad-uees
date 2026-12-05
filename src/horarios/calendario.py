"""Presentación del calendario de horario y sus choques (HU11 / SIPAD-120).

La detección vive en ``horarios/motor/choques.py``; aquí solo se ordenan sus
resultados para la pantalla.
"""
from academico.models import PlanEstudioCurso
from disponibilidad.models import DIAS

from .models import AsignacionHorario

DIAS_LABORABLES = (1, 2, 3, 4, 5)
NOMBRES_DIAS = dict(DIAS)


def niveles_por_curso(carrera):
    """Niveles en los que cada curso aparece en los planes de la carrera."""
    niveles = {}
    for curso_id, nivel in PlanEstudioCurso.objects.filter(plan__carrera=carrera).values_list("curso_id", "nivel"):
        niveles.setdefault(curso_id, set()).add(nivel)
    return niveles


def _nombre_bloque(asignacion):
    return f"{asignacion.paralelo.demanda.curso.nombre} ({asignacion.paralelo.codigo})"


def _describir(tipo, propia, otra, horario):
    """Devuelve el detalle del choque y su resumen para la tarjeta de móvil."""
    ambos = f"{_nombre_bloque(propia)} y {_nombre_bloque(otra)}"
    if tipo == "DOCENTE":
        detalle = f"{propia.docente} tiene dos clases a la misma hora: {ambos}."
        resumen = "Choque de docente: tiene dos clases a la misma hora."
    elif tipo == "AULA":
        detalle = f"El aula {propia.recurso.codigo} está asignada a la vez a {ambos}."
        resumen = f"Choque de aula: {propia.recurso.codigo} asignada a dos clases."
    else:
        detalle = f"{_nombre_bloque(propia)} tiene dos sesiones a la misma hora."
        resumen = "Choque de paralelo: dos sesiones a la misma hora."
    if otra.horario_id != horario.pk:
        externo = f" Cruza con el horario {otra.horario.estado} de {otra.horario.carrera.nombre}."
        detalle += externo
        resumen += externo
    return detalle, resumen


def detallar_choques(horario, choques):
    """Filas de la tabla «Detalle de choques» y mensajes por bloque."""
    ids = {i for c in choques for i in (c.asignacion_a_id, c.asignacion_b_id)}
    bloques = AsignacionHorario.objects.select_related(
        "horario__carrera", "docente", "recurso", "paralelo__demanda__curso"
    ).in_bulk(ids)
    filas, mensajes = [], {}
    for choque in sorted(choques, key=lambda c: (c.dia_semana, c.hora_inicio, c.tipo)):
        propia = bloques[choque.asignacion_a_id]
        otra = bloques[choque.asignacion_b_id]
        detalle, resumen = _describir(choque.tipo, propia, otra, horario)
        filas.append({
            "tipo": choque.tipo.capitalize(),
            "donde": f"{NOMBRES_DIAS[choque.dia_semana]} {choque.hora_inicio:%H:%M}",
            "detalle": detalle,
        })
        for bloque_id in (choque.asignacion_a_id, choque.asignacion_b_id):
            lista = mensajes.setdefault(bloque_id, [])
            if resumen not in lista:
                lista.append(resumen)
    return filas, mensajes


def armar_semana(asignaciones, franjas_extra=()):
    """Organiza los bloques por franja (escritorio) y por día (móvil).

    ``franjas_extra`` agrega filas sin bloques, como destinos de un movimiento.
    """
    codigos = sorted(set(DIAS_LABORABLES) | {a.dia_semana for a in asignaciones})
    franjas = sorted({(a.hora_inicio, a.hora_fin) for a in asignaciones} | set(franjas_extra))
    celdas = {}
    for a in asignaciones:
        celdas.setdefault((a.hora_inicio, a.hora_fin, a.dia_semana), []).append(a)
    filas = [
        {
            "inicio": inicio,
            "fin": fin,
            "celdas": [celdas.get((inicio, fin, dia), []) for dia in codigos],
            "por_dia": [(dia, celdas.get((inicio, fin, dia), [])) for dia in codigos],
        }
        for inicio, fin in franjas
    ]
    dias = [
        {
            "codigo": dia,
            "nombre": NOMBRES_DIAS[dia],
            "corto": NOMBRES_DIAS[dia][:3],
            "bloques": sorted((a for a in asignaciones if a.dia_semana == dia), key=lambda a: (a.hora_inicio, a.hora_fin)),
        }
        for dia in codigos
    ]
    # En móvil se abre primero un día con choques; si no hay, el primero con clases.
    activo = next(
        (d for d in dias if any(a.tiene_choque for a in d["bloques"])),
        next((d for d in dias if d["bloques"]), dias[0]),
    )
    return {"filas_semana": filas, "dias_semana": dias, "dia_activo": activo["codigo"]}
