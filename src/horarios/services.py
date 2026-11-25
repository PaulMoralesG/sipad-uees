# src/horarios/services.py
from dataclasses import asdict
from datetime import time
from typing import Any, Dict, Optional

from django.core.exceptions import ValidationError
from django.db import transaction

from .models import AsignacionHorario, Horario
from .motor.validador import validar_choques_bloque

ESTADOS_VIGENTES_CONFLICTO = ("Borrador", "Aprobado", "Publicado")


@transaction.atomic
def ajuste_horario_con_validacion(
    *,
    asignacion_id: int,
    nuevo_dia_semana: str,
    nueva_hora_inicio: time,
    nueva_hora_fin: time,
    nuevo_docente_id: Optional[int] = None,
    nuevo_recurso_id: Optional[int] = None,
    nuevo_paralelo_id: Optional[int] = None,
) -> Dict[str, Any]:
    """
    Mueve o modifica un bloque (AsignacionHorario) dentro de un horario en Borrador.
    Revalida choques de docente, aula y paralelo contra el Borrador en curso y
    contra los horarios Aprobados y Publicados del mismo período (SIPAD-53 / SIPAD-54).

    Retorna un diccionario estructurado con el resultado de la operación.
    """
    if nueva_hora_inicio >= nueva_hora_fin:
        return {
            "guardado": False,
            "motivo": "La hora de inicio debe ser estrictamente menor que la hora de fin.",
            "conflictos": [],
        }

    try:
        asignacion = (
            AsignacionHorario.objects.select_for_update()
            .select_related("horario", "horario__periodo", "paralelo", "docente", "recurso")
            .get(pk=asignacion_id)
        )
    except AsignacionHorario.DoesNotExist:
        return {
            "guardado": False,
            "motivo": f"No existe la asignación de horario con ID {asignacion_id}.",
            "conflictos": [],
        }

    horario_borrador = asignacion.horario

    # Regla SIPAD-53: Solo se permite ajustar bloques cuya versión esté en Borrador
    if horario_borrador.estado != "Borrador":
        return {
            "guardado": False,
            "motivo": (
                f"Operación denegada: el horario (v{horario_borrador.version}) está en estado "
                f"'{horario_borrador.estado}'. Solo se pueden ajustar horarios en 'Borrador'."
            ),
            "conflictos": [],
        }

    docente_objetivo_id = nuevo_docente_id or asignacion.docente_id
    recurso_objetivo_id = nuevo_recurso_id or asignacion.recurso_id
    paralelo_objetivo_id = nuevo_paralelo_id or asignacion.paralelo_id

    # Consulta del universo de asignaciones del mismo período en Borrador, Aprobado o Publicado.
    # Nota para PR #12: Si existen múltiples borradores en otras carreras del mismo período,
    # filtramos el Borrador de la carrera actual + todos los Aprobados/Publicados del período.
    from django.db.models import Q

    asignaciones_a_comparar = (
        AsignacionHorario.objects.select_related("horario", "paralelo", "docente", "recurso")
        .filter(horario__periodo_id=horario_borrador.periodo_id)
        .filter(
            Q(horario_id=horario_borrador.id)
            | Q(horario__estado__in=["Aprobado", "Publicado"])
        )
        .exclude(pk=asignacion.id)
    )

    conflictos = validar_choques_bloque(
        docente_id=docente_objetivo_id,
        recurso_id=recurso_objetivo_id,
        paralelo_id=paralelo_objetivo_id,
        dia_semana=nuevo_dia_semana,
        hora_inicio=nueva_hora_inicio,
        hora_fin=nueva_hora_fin,
        asignaciones_existentes=asignaciones_a_comparar,
        excluir_asignacion_id=asignacion.id,
    )

    if conflictos:
        resumen_motivos = " | ".join(c.detalle for c in conflictos)
        return {
            "guardado": False,
            "motivo": f"Choque de horario detectado: {resumen_motivos}",
            "conflictos": [asdict(c) for c in conflictos],
        }

    # Sin choques: persistimos el ajuste en la versión en Borrador
    asignacion.dia_semana = nuevo_dia_semana
    asignacion.hora_inicio = nueva_hora_inicio
    asignacion.hora_fin = nueva_hora_fin
    asignacion.docente_id = docente_objetivo_id
    asignacion.recurso_id = recurso_objetivo_id
    asignacion.paralelo_id = paralelo_objetivo_id
    asignacion.save(
        update_fields=[
            "dia_semana",
            "hora_inicio",
            "hora_fin",
            "docente_id",
            "recurso_id",
            "paralelo_id",
        ]
    )

    return {
        "guardado": True,
        "motivo": "Ajuste guardado correctamente en la versión en Borrador.",
        "asignacion_id": asignacion.id,
        "horario_id": horario_borrador.id,
        "version": horario_borrador.version,
        "conflictos": [],
    }