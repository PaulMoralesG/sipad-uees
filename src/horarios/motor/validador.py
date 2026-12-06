from dataclasses import dataclass
from typing import Iterable, List, Optional

from .choques import tipos_choque_bloque


@dataclass
class ConflictoHorario:
    tipo: str  # 'DOCENTE', 'AULA', 'PARALELO'
    origen: str  # 'BORRADOR', 'APROBADO', 'PUBLICADO'
    asignacion_conflictiva_id: int
    detalle: str


def validar_choques_bloque(
    *,
    docente_id: int,
    recurso_id: int,
    paralelo_id: int,
    dia_semana: int,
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

        tipos = tipos_choque_bloque(
            docente_id=docente_id,
            recurso_id=recurso_id,
            paralelo_id=paralelo_id,
            dia_semana=dia_semana,
            hora_inicio=hora_inicio,
            hora_fin=hora_fin,
            candidata=asig,
        )
        if not tipos:
            continue

        estado_origen = getattr(asig.horario, "estado", "DESCONOCIDO").upper()

        if "DOCENTE" in tipos:
            conflictos.append(
                ConflictoHorario(
                    tipo="DOCENTE",
                    origen=estado_origen,
                    asignacion_conflictiva_id=asig.id,
                    detalle=(
                        f"El docente ya tiene clase asignada ({asig.paralelo}) "
                        f"el {asig.get_dia_semana_display()} de {asig.hora_inicio} a {asig.hora_fin} "
                        f"en horario {estado_origen}."
                    ),
                )
            )

        if "AULA" in tipos:
            conflictos.append(
                ConflictoHorario(
                    tipo="AULA",
                    origen=estado_origen,
                    asignacion_conflictiva_id=asig.id,
                    detalle=(
                        f"El aula/recurso ya está ocupada por {asig.paralelo} "
                        f"el {asig.get_dia_semana_display()} de {asig.hora_inicio} a {asig.hora_fin} "
                        f"en horario {estado_origen}."
                    ),
                )
            )

        if "PARALELO" in tipos:
            conflictos.append(
                ConflictoHorario(
                    tipo="PARALELO",
                    origen=estado_origen,
                    asignacion_conflictiva_id=asig.id,
                    detalle=(
                        f"El paralelo ya tiene otra sesión programada "
                        f"el {asig.get_dia_semana_display()} de {asig.hora_inicio} a {asig.hora_fin} "
                        f"en horario {estado_origen}."
                    ),
                )
            )

    return conflictos
