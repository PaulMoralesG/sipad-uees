"""Detección de choques de horario (HU11 / SIPAD-33, SIPAD-53, SIPAD-54).

Detecta conflictos de docente, aula (recurso) y paralelo cuando dos clases se
cruzan en el mismo día y hora, comparando contra:
  1. La propuesta en curso (el ``Horario`` evaluado o su lista de asignaciones),
     excluyendo el bloque que se está reemplazando/moviendo.
  2. Los horarios vigentes del mismo período en estado ``Aprobado`` o
     ``Publicado`` según las reglas de vigencia de SIPAD-53 / SIPAD-54.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, List, Optional

from django.db.models import Exists, OuterRef, Q, Subquery

from horarios.models import AsignacionHorario, Horario


ESTADOS_VIGENTES_SIPAD53 = ("Aprobado", "Publicado")


@dataclass
class ChoqueHorario:
    """Representa un conflicto detectado entre dos asignaciones de horario."""

    tipo: str  # "DOCENTE", "AULA", "PARALELO"
    origen: str  # "BORRADOR", "APROBADO", "PUBLICADO", "EN_REVISION", "RECHAZADO"
    asignacion_a_id: Optional[int]
    asignacion_b_id: Optional[int]
    dia_semana: int
    hora_inicio: object
    hora_fin: object
    detalle: str


def se_solapan(dia_a, inicio_a, fin_a, dia_b, inicio_b, fin_b) -> bool:
    """Devuelve True si dos franjas del mismo día se superponen.

    Las franjas son intervalos [inicio, fin): una clase que termina a las 09:00
    no choca con otra que empieza a las 09:00.
    """
    return dia_a == dia_b and inicio_a < fin_b and inicio_b < fin_a


def tipos_choque_bloque(
    *, docente_id, recurso_id, paralelo_id, dia_semana, hora_inicio, hora_fin, candidata,
) -> tuple[str, ...]:
    """Compara una franja propuesta con otra asignación."""
    if not se_solapan(
        dia_semana, hora_inicio, hora_fin,
        candidata.dia_semana, candidata.hora_inicio, candidata.hora_fin,
    ):
        return ()

    return tuple(
        tipo for tipo, mismo_recurso in (
            ("DOCENTE", docente_id == candidata.docente_id),
            ("AULA", recurso_id == candidata.recurso_id),
            ("PARALELO", paralelo_id == candidata.paralelo_id),
        )
        if mismo_recurso
    )


def obtener_horarios_vigentes_periodo(periodo_id: int):
    """Retorna el QuerySet de horarios vigentes (Aprobado / Publicado) del período (SIPAD-53).

    Regla SIPAD-53:
      - Cuentan como vigentes los estados ``Aprobado`` y ``Publicado``.
      - Por cada carrera y estado vigente se toma la última versión.
      - Si una carrera ya tiene una versión ``Publicado`` posterior a una versión
        ``Aprobado``, la versión ``Aprobado`` anterior queda reemplazada y deja de
        ser vigente.
    """
    horarios = Horario.objects.filter(periodo_id=periodo_id)
    ultimas_versiones = horarios.filter(
        carrera_id=OuterRef("carrera_id"),
        estado=OuterRef("estado"),
    ).order_by("-version")
    aprobaciones_reemplazadas = horarios.filter(
        carrera_id=OuterRef("carrera_id"),
        estado="Publicado",
        version__gt=OuterRef("version"),
    )
    return horarios.filter(
        estado__in=ESTADOS_VIGENTES_SIPAD53,
        pk=Subquery(ultimas_versiones.values("pk")[:1]),
    ).exclude(Q(estado="Aprobado") & Exists(aprobaciones_reemplazadas))


def _etiqueta_dia(asignacion) -> str:
    if hasattr(asignacion, "get_dia_semana_display"):
        return asignacion.get_dia_semana_display()
    return str(asignacion.dia_semana)


def _etiqueta_estado(asignacion) -> str:
    horario = getattr(asignacion, "horario", None)
    estado = getattr(horario, "estado", "DESCONOCIDO")
    return str(estado).upper()


def _comparar_par_asignaciones(asig_a, asig_b) -> List[ChoqueHorario]:
    """Reporta los conflictos de dos asignaciones y su intervalo de cruce."""
    tipos = tipos_choque_bloque(
        docente_id=asig_a.docente_id,
        recurso_id=asig_a.recurso_id,
        paralelo_id=asig_a.paralelo_id,
        dia_semana=asig_a.dia_semana,
        hora_inicio=asig_a.hora_inicio,
        hora_fin=asig_a.hora_fin,
        candidata=asig_b,
    )
    if not tipos:
        return []

    conflictos: List[ChoqueHorario] = []
    origen = _etiqueta_estado(asig_b)
    dia_txt = _etiqueta_dia(asig_b)
    solape_ini = max(asig_a.hora_inicio, asig_b.hora_inicio)
    solape_fin = min(asig_a.hora_fin, asig_b.hora_fin)

    if "DOCENTE" in tipos:
        conflictos.append(
            ChoqueHorario(
                tipo="DOCENTE",
                origen=origen,
                asignacion_a_id=getattr(asig_a, "id", None),
                asignacion_b_id=getattr(asig_b, "id", None),
                dia_semana=asig_a.dia_semana,
                hora_inicio=solape_ini,
                hora_fin=solape_fin,
                detalle=(
                    f"Choque de DOCENTE ({asig_a.docente}): {asig_a.paralelo} se cruza con "
                    f"{asig_b.paralelo} el {dia_txt} de {asig_b.hora_inicio} a {asig_b.hora_fin} "
                    f"(horario {origen})."
                ),
            )
        )

    if "AULA" in tipos:
        conflictos.append(
            ChoqueHorario(
                tipo="AULA",
                origen=origen,
                asignacion_a_id=getattr(asig_a, "id", None),
                asignacion_b_id=getattr(asig_b, "id", None),
                dia_semana=asig_a.dia_semana,
                hora_inicio=solape_ini,
                hora_fin=solape_fin,
                detalle=(
                    f"Choque de AULA ({asig_a.recurso}): {asig_a.paralelo} se cruza con "
                    f"{asig_b.paralelo} el {dia_txt} de {asig_b.hora_inicio} a {asig_b.hora_fin} "
                    f"(horario {origen})."
                ),
            )
        )

    if "PARALELO" in tipos:
        conflictos.append(
            ChoqueHorario(
                tipo="PARALELO",
                origen=origen,
                asignacion_a_id=getattr(asig_a, "id", None),
                asignacion_b_id=getattr(asig_b, "id", None),
                dia_semana=asig_a.dia_semana,
                hora_inicio=solape_ini,
                hora_fin=solape_fin,
                detalle=(
                    f"Choque de PARALELO ({asig_a.paralelo}): dos sesiones del mismo paralelo se cruzan "
                    f"el {dia_txt} de {asig_b.hora_inicio} a {asig_b.hora_fin} "
                    f"(horario {origen})."
                ),
            )
        )

    return conflictos


def detectar_choques_asignacion(
    asignacion_objetivo,
    *,
    asignaciones_propuesta: Optional[Iterable] = None,
    asignaciones_vigentes: Optional[Iterable] = None,
    incluir_vigentes_periodo: bool = True,
    excluir_asignacion_id: Optional[int] = None,
) -> List[ChoqueHorario]:
    """Detecta choques para un bloque puntual contra la propuesta en curso y los horarios vigentes.

    Aplica SIPAD-53 y SIPAD-54:
      - Compara contra las asignaciones de la propuesta en curso.
      - Compara contra las asignaciones de horarios vigentes (``Aprobado`` y ``Publicado``)
        del mismo período.
      - Excluye el bloque que se está reemplazando/moviendo (tanto por ``asignacion_objetivo.id``
        como por ``excluir_asignacion_id``).
    """
    ids_excluidos = set()
    if getattr(asignacion_objetivo, "id", None) is not None:
        ids_excluidos.add(asignacion_objetivo.id)
    if excluir_asignacion_id is not None:
        ids_excluidos.add(excluir_asignacion_id)

    horario_obj = getattr(asignacion_objetivo, "horario", None)
    periodo_id = getattr(horario_obj, "periodo_id", None)

    if asignaciones_propuesta is None:
        if getattr(horario_obj, "pk", None) is not None:
            asignaciones_propuesta = list(
                AsignacionHorario.objects.select_related(
                    "horario", "docente", "recurso", "paralelo__demanda__curso"
                ).filter(horario_id=horario_obj.pk)
            )
        else:
            asignaciones_propuesta = []

    if not incluir_vigentes_periodo:
        asignaciones_vigentes = ()
    elif asignaciones_vigentes is None:
        if periodo_id is not None:
            vigentes_qs = obtener_horarios_vigentes_periodo(periodo_id)
            if getattr(horario_obj, "pk", None) is not None:
                vigentes_qs = vigentes_qs.exclude(pk=horario_obj.pk)
            asignaciones_vigentes = list(
                AsignacionHorario.objects.select_related(
                    "horario", "docente", "recurso", "paralelo__demanda__curso"
                ).filter(horario_id__in=vigentes_qs)
            )
        else:
            asignaciones_vigentes = []

    conflictos: List[ChoqueHorario] = []
    vistas: set[int] = set()

    for candidata in list(asignaciones_propuesta) + list(asignaciones_vigentes):
        cand_id = getattr(candidata, "id", None)
        if cand_id is not None:
            if cand_id in ids_excluidos or cand_id in vistas:
                continue
            vistas.add(cand_id)
        elif candidata is asignacion_objetivo:
            continue

        conflictos.extend(_comparar_par_asignaciones(asignacion_objetivo, candidata))

    return conflictos


def detectar_choques_horario(
    horario: Horario,
    *,
    incluir_vigentes_periodo: bool = True,
    excluir_asignacion_id: Optional[int] = None,
) -> List[ChoqueHorario]:
    """Recorre todas las ``AsignacionHorario`` de un ``Horario`` y devuelve sus choques (SIPAD-33).

    Evalúa:
      1. Choques internos entre bloques de la misma propuesta en curso (sin duplicar pares A-B / B-A).
      2. Choques externos contra horarios vigentes (``Aprobado`` y ``Publicado``) del mismo período
         según SIPAD-53 / SIPAD-54.
      3. Excluye el bloque indicado en ``excluir_asignacion_id`` si se está reemplazando una asignación.
    """
    asignaciones_propuesta = list(
        AsignacionHorario.objects.select_related(
            "horario", "docente", "recurso", "paralelo__demanda__curso"
        )
        .filter(horario_id=horario.pk)
        .order_by("dia_semana", "hora_inicio", "id")
    )
    if excluir_asignacion_id is not None:
        asignaciones_propuesta = [
            a for a in asignaciones_propuesta if a.id != excluir_asignacion_id
        ]

    asignaciones_vigentes: List[AsignacionHorario] = []
    if incluir_vigentes_periodo:
        vigentes_qs = obtener_horarios_vigentes_periodo(horario.periodo_id).exclude(pk=horario.pk)
        asignaciones_vigentes = list(
            AsignacionHorario.objects.select_related(
                "horario", "docente", "recurso", "paralelo__demanda__curso"
            )
            .filter(horario_id__in=vigentes_qs)
            .order_by("dia_semana", "hora_inicio", "id")
        )
        if excluir_asignacion_id is not None:
            asignaciones_vigentes = [
                a for a in asignaciones_vigentes if a.id != excluir_asignacion_id
            ]

    conflictos: List[ChoqueHorario] = []

    # 1. Pares internos dentro de la propuesta en curso (i < j evita duplicar A vs B y B vs A)
    total = len(asignaciones_propuesta)
    for i in range(total):
        for j in range(i + 1, total):
            conflictos.extend(
                _comparar_par_asignaciones(
                    asignaciones_propuesta[i],
                    asignaciones_propuesta[j],
                )
            )

    # 2. Comparación de cada bloque de la propuesta contra los horarios vigentes del período
    for asig_prop in asignaciones_propuesta:
        for asig_vig in asignaciones_vigentes:
            conflictos.extend(
                _comparar_par_asignaciones(
                    asig_prop,
                    asig_vig,
                )
            )

    return conflictos
