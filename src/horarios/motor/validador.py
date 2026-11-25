# src/horarios/motor/validador.py
from dataclasses import dataclass
from typing import Iterable, List, Optional


@dataclass
class ConflictoHorario:
    tipo: str  # 'DOCENTE', 'AULA', 'PARALELO'
    origen: str  # 'BORRADOR', 'APROBADO', 'PUBLICADO'
    asignacion_conflictiva_id: int
    detalle: str


def hay_solapamiento_franja(
    dia_a: str, inicio_a, fin_a,
    dia_b: str, inicio_b, fin_b
) -> bool:
    if dia_a != dia_b:
        return False
    return inicio_a < fin_b and fin_a > inicio_b


def validar_choques_bloque(
    *,
    docente_id: int,
    recurso_id: int,
    paralelo_id: int,
    dia_semana: str,
    hora_inicio,
    hora_fin,
    asignaciones_existentes: Iterable,
    excluir_asignacion_id: Optional[int] = None,
) -> List[ConflictoHorario]:
    """
    Evalúa choques de docente, aula (recurso) y paralelo contra un conjunto
    de asignaciones del mismo período, excluyendo el bloque que se está moviendo.
    """
    conflictos: List[ConflictoHorario] = []

    for asig in asignaciones_existentes:
        if excluir_asignacion_id and asig.id == excluir_asignacion_id:
            continue

        if not hay_solapamiento_franja(
            dia_semana, hora_inicio, hora_fin,
            asig.dia_semana, asig.hora_inicio, asig.hora_fin
        ):
            continue

        estado_origen = getattr(asig.horario, "estado", "DESCONOCIDO").upper()

        if asig.docente_id == docente_id:
            conflictos.append(
                ConflictoHorario(
                    tipo="DOCENTE",
                    origen=estado_origen,
                    asignacion_conflictiva_id=asig.id,
                    detalle=(
                        f"El docente ya tiene clase asignada ({asig.paralelo}) "
                        f"el {asig.dia_semana} de {asig.hora_inicio} a {asig.hora_fin} "
                        f"en horario {estado_origen}."
                    ),
                )
            )

        if asig.recurso_id == recurso_id:
            conflictos.append(
                ConflictoHorario(
                    tipo="AULA",
                    origen=estado_origen,
                    asignacion_conflictiva_id=asig.id,
                    detalle=(
                        f"El aula/recurso ya está ocupada por {asig.paralelo} "
                        f"el {asig.dia_semana} de {asig.hora_inicio} a {asig.hora_fin} "
                        f"en horario {estado_origen}."
                    ),
                )
            )

        if asig.paralelo_id == paralelo_id:
            conflictos.append(
                ConflictoHorario(
                    tipo="PARALELO",
                    origen=estado_origen,
                    asignacion_conflictiva_id=asig.id,
                    detalle=(
                        f"El paralelo ya tiene otra sesión programada "
                        f"el {asig.dia_semana} de {asig.hora_inicio} a {asig.hora_fin} "
                        f"en horario {estado_origen}."
                    ),
                )
            )

    return conflictos