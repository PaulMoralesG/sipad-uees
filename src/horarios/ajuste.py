"""Ajuste manual del horario con cambios pendientes (HU12 / SIPAD-124).

Cada movimiento se revalida contra el horario en edición y los vigentes del
período sin guardarlo: queda pendiente en la sesión hasta «Guardar horario».
Al guardar se aplica con ``ajuste_horario_con_validacion`` (SIPAD-123), que
vuelve a comprobar los choques y la disponibilidad docente.
"""
from datetime import date, datetime, time

from django.db import transaction

from academico.models import Franja, PeriodoAcademico
from auditoria.services import registrar_auditoria
from demanda.models import Demanda
from disponibilidad.services import cubre_disponibilidad_docente

from .calendario import NOMBRES_DIAS
from .models import AsignacionHorario
from .motor.choques import obtener_horarios_vigentes_periodo, tipos_choque_bloque
from .motor.validador import validar_choques_bloque
from .services import AVISO_DISPONIBILIDAD, ajuste_horario_con_validacion

FORMATO_HORA = "%H:%M"
MENSAJE_HORARIO_SIN_BLOQUES = (
    "Este horario no tiene bloques asignados. "
    "Revisa si hay paralelos en la demanda. "
    "Carga la disponibilidad de los docentes dentro de la jornada si hace falta y vuelve a generar la propuesta."
)


class AjusteRechazado(Exception):
    """Un cambio pendiente ya no se puede guardar."""


class AjusteDesactualizado(AjusteRechazado):
    """Otra sesión movió el bloque después de que se preparó el cambio."""

    def __init__(self, mensaje, bloque_id):
        super().__init__(mensaje)
        self.bloque_id = bloque_id


def _clave(horario_id):
    return f"ajuste_horario_{horario_id}"


def leer_pendientes(request, horario):
    # Un horario que ya no es Borrador no admite cambios pendientes.
    if horario.estado != "Borrador":
        return []
    return list(request.session.get(_clave(horario.pk), []))


def escribir_pendientes(request, horario, pendientes):
    if pendientes:
        request.session[_clave(horario.pk)] = pendientes
    else:
        request.session.pop(_clave(horario.pk), None)
    request.session.modified = True


def hora(texto):
    return datetime.strptime(texto, FORMATO_HORA).time()


def _minutos(inicio, fin):
    return (datetime.combine(date.min, fin) - datetime.combine(date.min, inicio)).seconds // 60


def _sumar(inicio, minutos):
    """Hora de fin, o None si la clase pasaría de medianoche."""
    total = inicio.hour * 60 + inicio.minute + minutos
    return time(total // 60, total % 60) if total < 24 * 60 else None


def cargar_vista(horario, pendientes):
    """Bloques del horario con los cambios pendientes ya aplicados, y los vigentes del período."""
    bloques = list(
        AsignacionHorario.objects.filter(horario=horario).select_related(
            "horario", "docente", "recurso", "paralelo__demanda__curso"
        ).order_by("dia_semana", "hora_inicio", "paralelo__demanda__curso__codigo", "paralelo__codigo", "pk")
    )
    por_id = {b.pk: b for b in bloques}
    for b in bloques:
        b.minutos = _minutos(b.hora_inicio, b.hora_fin)
        b.movido = False
    for p in pendientes:
        b = por_id.get(p["id"])
        if b is not None:
            b.dia_semana, b.hora_inicio, b.hora_fin, b.movido = p["dia"], hora(p["inicio"]), hora(p["fin"]), True
    vigentes = list(
        AsignacionHorario.objects.filter(
            horario_id__in=obtener_horarios_vigentes_periodo(horario.periodo_id).exclude(pk=horario.pk)
        ).select_related("horario__carrera", "docente", "recurso", "paralelo__demanda__curso")
    )
    return bloques, vigentes


def marcar_choques(bloques, vigentes):
    """Marca ``tiene_choque`` en cada bloque y devuelve cuántos choques hay."""
    en_choque, total = set(), 0
    comparaciones = [(a, b) for i, a in enumerate(bloques) for b in bloques[i + 1:]]
    comparaciones += [(a, v) for a in bloques for v in vigentes]
    for a, b in comparaciones:
        tipos = tipos_choque_bloque(
            docente_id=a.docente_id, recurso_id=a.recurso_id, paralelo_id=a.paralelo_id,
            dia_semana=a.dia_semana, hora_inicio=a.hora_inicio, hora_fin=a.hora_fin, candidata=b,
        )
        if tipos:
            total += len(tipos)
            en_choque.add(a.pk)
            if b.horario_id == a.horario_id:
                en_choque.add(b.pk)
    for a in bloques:
        a.tiene_choque = a.pk in en_choque
    return total


def franjas_de_la_jornada(horario):
    """Franjas de las jornadas de la demanda del horario, para ofrecer más horas de destino."""
    jornadas = Demanda.objects.filter(periodo_id=horario.periodo_id, carrera_id=horario.carrera_id).values("jornada_id")
    return {(f.hora_inicio, f.hora_fin) for f in Franja.objects.filter(jornada_id__in=jornadas)}


def _nombre(bloque):
    return f"{bloque.paralelo.demanda.curso.nombre} ({bloque.paralelo.codigo})"


def _motivo(conflicto, propio, otros):
    otro = next(o for o in otros if o.pk == conflicto.asignacion_conflictiva_id)
    cuando = f"el {NOMBRES_DIAS[otro.dia_semana]} {otro.hora_inicio:%H:%M}"
    if conflicto.tipo == "DOCENTE":
        return f"el docente {propio.docente} ya tiene clase {cuando}"
    if conflicto.tipo == "AULA":
        return f"el aula {propio.recurso.codigo} ya está ocupada {cuando}"
    return f"el paralelo {_nombre(propio)} ya tiene otra sesión {cuando}"


def probar_movimiento(bloques, vigentes, bloque_id, dia, inicio):
    """Revisa un movimiento sin guardarlo.

    Devuelve ``(estado, mensaje, fin)`` con estado ``valido``, ``choque``,
    ``igual`` (mismo lugar) o ``error``.
    """
    bloque = next((b for b in bloques if b.pk == bloque_id), None)
    if bloque is None:
        return "error", "No se encontró el bloque que quieres mover.", None
    if dia not in NOMBRES_DIAS:
        return "error", "El día elegido no es válido.", None
    fin = _sumar(inicio, bloque.minutos)
    if fin is None:
        return "error", "La clase terminaría después de medianoche.", None
    if (dia, inicio) == (bloque.dia_semana, bloque.hora_inicio):
        return "igual", "", fin
    otros = [b for b in bloques if b.pk != bloque.pk] + vigentes
    conflictos = validar_choques_bloque(
        docente_id=bloque.docente_id, recurso_id=bloque.recurso_id, paralelo_id=bloque.paralelo_id,
        dia_semana=dia, hora_inicio=inicio, hora_fin=fin, asignaciones_existentes=otros,
        excluir_asignacion_id=bloque.pk,
    )
    if conflictos:
        motivos = "; ".join(dict.fromkeys(_motivo(c, bloque, otros) for c in conflictos))
        return "choque", f"Choque: {motivos}. El bloque vuelve a su lugar.", fin
    if not cubre_disponibilidad_docente(
        docente_id=bloque.docente_id, periodo_id=bloque.horario.periodo_id, dia_semana=dia, inicio=inicio, fin=fin,
    ):
        return "error", f"{AVISO_DISPONIBILIDAD} El bloque vuelve a su lugar.", fin
    return "valido", f"Movimiento válido: {_nombre(bloque)} pasó a {NOMBRES_DIAS[dia]} {inicio:%H:%M}. Sin choques.", fin


def registrar_movimiento(pendientes, bloque, dia, inicio, fin):
    """Agrega el movimiento. ``bloque`` trae la posición actual con los pendientes aplicados."""
    return pendientes + [{
        "id": bloque.pk, "dia": dia, "inicio": inicio.strftime(FORMATO_HORA), "fin": fin.strftime(FORMATO_HORA),
        "de_dia": bloque.dia_semana, "de_inicio": bloque.hora_inicio.strftime(FORMATO_HORA),
        "nombre": _nombre(bloque),
    }]


def guardar_pendientes(horario, pendientes, usuario):
    """Aplica todos los cambios pendientes o ninguno."""
    with transaction.atomic():
        # Mismo bloqueo que toma el servicio: la comprobación y la escritura no se cruzan.
        PeriodoAcademico.objects.select_for_update().get(pk=horario.periodo_id)
        for p in pendientes:
            actual = AsignacionHorario.objects.select_for_update().filter(pk=p["id"], horario=horario).first()
            if actual is None or (actual.dia_semana, actual.hora_inicio) != (p["de_dia"], hora(p["de_inicio"])):
                raise AjusteDesactualizado(
                    f"{p['nombre']} cambió en otra sesión. Se descartó tu cambio pendiente de esa clase; "
                    "revisa el horario actualizado y vuelve a guardar.",
                    p["id"],
                )
            resultado = ajuste_horario_con_validacion(
                asignacion_id=p["id"], nuevo_dia_semana=p["dia"],
                nueva_hora_inicio=hora(p["inicio"]), nueva_hora_fin=hora(p["fin"]),
            )
            if not resultado["guardado"]:
                raise AjusteRechazado(f"{p['nombre']}: {resultado['motivo']}")
        registrar_auditoria(
            usuario, "horario", horario.pk, "MODIFICAR",
            f"Ajuste manual: {len(pendientes)} cambio(s) en {horario.carrera.codigo} ({horario.periodo.codigo}) v{horario.version}.",
        )
