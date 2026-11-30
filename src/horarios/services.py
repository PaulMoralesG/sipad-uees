from dataclasses import asdict
from datetime import time

from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Q

from academico.models import PeriodoAcademico
from disponibilidad.models import DIAS

from .models import AsignacionHorario, Horario
from .motor.choques import (
    detectar_choques_horario,
    obtener_horarios_vigentes_periodo,
)
from .motor.validador import validar_choques_bloque


def _rechazar_ajuste(motivo, conflictos=()):
    return {
        "guardado": False,
        "motivo": motivo,
        "conflictos": [asdict(conflicto) for conflicto in conflictos],
    }


def _horarios_vigentes(periodo_id):
    return obtener_horarios_vigentes_periodo(periodo_id)


@transaction.atomic
def ajuste_horario_con_validacion(
    *,
    asignacion_id: int,
    nuevo_dia_semana: int | str,
    nueva_hora_inicio: time,
    nueva_hora_fin: time,
    nuevo_docente_id: int | None = None,
    nuevo_recurso_id: int | None = None,
    nuevo_paralelo_id: int | None = None,
) -> dict:
    """Valida y guarda un cambio en Borrador según SIPAD-53 y SIPAD-54."""
    if isinstance(nuevo_dia_semana, str):
        codigos = {nombre.casefold(): codigo for codigo, nombre in DIAS}
        nuevo_dia_semana = codigos.get(
            nuevo_dia_semana.strip().casefold(), nuevo_dia_semana,
        )

    try:
        dia = AsignacionHorario._meta.get_field("dia_semana").clean(nuevo_dia_semana, None)
        inicio = AsignacionHorario._meta.get_field("hora_inicio").clean(nueva_hora_inicio, None)
        fin = AsignacionHorario._meta.get_field("hora_fin").clean(nueva_hora_fin, None)
    except ValidationError as error:
        return _rechazar_ajuste(" ".join(error.messages))

    try:
        periodo_id = AsignacionHorario.objects.values_list("horario__periodo_id", flat=True).get(pk=asignacion_id)
        # Serializa los ajustes concurrentes entre carreras del mismo período.
        PeriodoAcademico.objects.select_for_update().get(pk=periodo_id)
        asignacion = (
            AsignacionHorario.objects.select_for_update().select_related("horario")
            .get(pk=asignacion_id, horario__periodo_id=periodo_id)
        )
    except (AsignacionHorario.DoesNotExist, PeriodoAcademico.DoesNotExist):
        return _rechazar_ajuste(f"No existe la asignación de horario con ID {asignacion_id}.")

    horario = asignacion.horario
    if horario.estado != "Borrador":
        return _rechazar_ajuste(
            f"El horario v{horario.version} está en estado {horario.estado}. "
            "Solo se pueden ajustar horarios en Borrador."
        )

    asignacion.dia_semana = dia
    asignacion.hora_inicio = inicio
    asignacion.hora_fin = fin
    if nuevo_docente_id is not None:
        asignacion.docente_id = nuevo_docente_id
    if nuevo_recurso_id is not None:
        asignacion.recurso_id = nuevo_recurso_id
    if nuevo_paralelo_id is not None:
        asignacion.paralelo_id = nuevo_paralelo_id

    try:
        asignacion.full_clean()
    except ValidationError as error:
        return _rechazar_ajuste(" ".join(error.messages))

    demanda = asignacion.paralelo.demanda
    if demanda.periodo_id != horario.periodo_id or demanda.carrera_id != horario.carrera_id:
        return _rechazar_ajuste("El paralelo debe pertenecer al período y a la carrera del horario.")

    candidatas = (
        AsignacionHorario.objects.select_related("horario", "paralelo__demanda__curso")
        .filter(
            Q(horario_id=horario.pk) | Q(horario_id__in=_horarios_vigentes(periodo_id)),
            Q(docente_id=asignacion.docente_id)
            | Q(recurso_id=asignacion.recurso_id)
            | Q(paralelo_id=asignacion.paralelo_id),
            dia_semana=dia,
        )
        .exclude(pk=asignacion.pk)
    )
    conflictos = validar_choques_bloque(
        docente_id=asignacion.docente_id,
        recurso_id=asignacion.recurso_id,
        paralelo_id=asignacion.paralelo_id,
        dia_semana=dia,
        hora_inicio=inicio,
        hora_fin=fin,
        asignaciones_existentes=candidatas,
    )
    if conflictos:
        resumen = " | ".join(conflicto.detalle for conflicto in conflictos)
        return _rechazar_ajuste(f"Choque de horario detectado: {resumen}", conflictos)

    asignacion.save(update_fields=["dia_semana", "hora_inicio", "hora_fin", "docente", "recurso", "paralelo"])
    return {
        "guardado": True,
        "motivo": "Ajuste guardado correctamente en la versión en Borrador.",
        "asignacion_id": asignacion.pk,
        "horario_id": horario.pk,
        "version": horario.version,
        "conflictos": [],
    }


@transaction.atomic
def alternar_estado_regla_servicio(*, regla_id: int, usuario=None) -> dict:
    """Activa o desactiva una regla del generador sin modificar código y registra auditoría (HU16 / RF17)."""
    from auditoria.services import registrar_auditoria
    from .models import ReglaAsignacion

    try:
        regla = ReglaAsignacion.objects.select_for_update().get(pk=regla_id)
    except ReglaAsignacion.DoesNotExist:
        return {
            "actualizada": False,
            "motivo": f"No existe la regla de asignación con ID {regla_id}.",
        }

    regla.activa = not regla.activa
    if regla.activa:
        try:
            regla.full_clean()
        except ValidationError as error:
            return {"actualizada": False, "motivo": " ".join(error.messages)}
    regla.save(update_fields=["activa"])
    estado_txt = "activada" if regla.activa else "desactivada"

    if usuario is not None:
        registrar_auditoria(
            usuario,
            "regla_asignacion",
            regla.pk,
            "MODIFICAR" if regla.activa else "DESACTIVAR",
            f"Regla {regla} {estado_txt} para las siguientes generaciones de horario.",
        )

    return {
        "actualizada": True,
        "regla_id": regla.pk,
        "codigo": regla.codigo,
        "activa": regla.activa,
        "motivo": f"Regla '{regla.codigo}' {estado_txt}. Aplicará en la siguiente generación de horario.",
    }


def generar_propuesta_horario_servicio(
    *,
    periodo_id: int,
    carrera_id: int,
    usuario=None,
    observacion: str = "",
) -> dict:
    """Punto de entrada de servicio para generar una propuesta de horario en Borrador (HU10)."""
    from dataclasses import asdict
    from academico.models import Carrera
    from .motor.generador import generar_propuesta_horario

    try:
        periodo = PeriodoAcademico.objects.get(pk=periodo_id)
        carrera = Carrera.objects.get(pk=carrera_id)
    except (PeriodoAcademico.DoesNotExist, Carrera.DoesNotExist):
        return {
            "generado": False,
            "motivo": "El período académico o la carrera especificados no existen.",
        }

    resultado = generar_propuesta_horario(
        periodo=periodo,
        carrera=carrera,
        usuario=usuario,
        observacion=observacion,
    )
    return {
        "generado": True,
        "horario_id": resultado.horario.pk,
        "version": resultado.horario.version,
        "estado": resultado.horario.estado,
        "total_paralelos": resultado.total_paralelos,
        "paralelos_asignados": resultado.paralelos_asignados,
        "porcentaje_asignacion": resultado.porcentaje_asignacion,
        "asignaciones_creadas": resultado.asignaciones_creadas,
        "no_asignados": [asdict(item) for item in resultado.no_asignados],
        "observacion": resultado.horario.observacion,
    }


def verificar_choques_horario_servicio(
    *,
    horario_id: int,
    excluir_asignacion_id: int | None = None,
) -> dict:
    """Evalúa y retorna los choques de un horario contra la propuesta y los vigentes (HU11 / SIPAD-33)."""
    try:
        horario = Horario.objects.select_related("periodo", "carrera").get(pk=horario_id)
    except Horario.DoesNotExist:
        return {
            "existe": False,
            "motivo": f"No existe el horario con ID {horario_id}.",
            "total_choques": 0,
            "choques": [],
        }

    choques = detectar_choques_horario(
        horario,
        incluir_vigentes_periodo=True,
        excluir_asignacion_id=excluir_asignacion_id,
    )
    return {
        "existe": True,
        "horario_id": horario.pk,
        "estado": horario.estado,
        "version": horario.version,
        "tiene_choques": bool(choques),
        "total_choques": len(choques),
        "choques": [asdict(c) for c in choques],
    }
