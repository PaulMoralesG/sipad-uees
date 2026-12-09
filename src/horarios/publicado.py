"""Consulta del horario publicado vigente (HU14 / SIPAD-129).

La vigencia es la misma que usa la pantalla Mi horario (SIPAD-130) y el motor
(SIPAD-53 / SIPAD-54): por cada carrera cuenta solo la última versión en estado
Publicado. Un Borrador, una revisión o una aprobación posterior no la reemplazan.
"""
from academico.models import Carrera, Docente, PeriodoAcademico, Recurso
from demanda.models import Paralelo

from .models import AsignacionHorario, Horario
from .motor.choques import obtener_horarios_vigentes_periodo


def periodo_con_publicado(periodo_id=None, carrera_id=None):
    """Período pedido, o el más reciente que ya tiene un horario Publicado.

    Con ``carrera_id`` busca el más reciente en que esa carrera tiene un Publicado (SIPAD-153).
    """
    if periodo_id:
        return PeriodoAcademico.objects.filter(pk=periodo_id).first()
    publicados = Horario.objects.filter(estado="Publicado")
    if carrera_id:
        publicados = publicados.filter(carrera_id=carrera_id)
    ultimo = (
        publicados
        .select_related("periodo")
        .order_by("-periodo__fecha_inicio", "-pk")
        .first()
    )
    return ultimo.periodo if ultimo else None


def horarios_publicados_vigentes(periodo, carrera_id=None):
    """Última versión Publicada de cada carrera. Una versión posterior no publicada no entra."""
    publicados = (
        obtener_horarios_vigentes_periodo(periodo.pk)
        .filter(estado="Publicado")
        .select_related("carrera", "periodo")
    )
    if carrera_id:
        publicados = publicados.filter(carrera_id=carrera_id)
    return list(publicados.order_by("carrera_id"))


def asignaciones_publicadas(horarios, *, docente_id=None, paralelo_id=None, aula_id=None, cursos_ids=None):
    """Bloques de los horarios dados. ``cursos_ids`` limita a esos cursos (nivel del estudiante)."""
    if not horarios:
        return []
    consulta = (
        AsignacionHorario.objects.filter(horario_id__in=[horario.pk for horario in horarios])
        .select_related(
            "horario__carrera",
            "horario__periodo",
            "paralelo__demanda__curso",
            "docente",
            "recurso",
        )
        .order_by("dia_semana", "hora_inicio", "paralelo__demanda__curso__codigo", "id")
    )
    if docente_id:
        consulta = consulta.filter(docente_id=docente_id)
    if paralelo_id:
        consulta = consulta.filter(paralelo_id=paralelo_id)
    if aula_id:
        consulta = consulta.filter(recurso_id=aula_id)
    if cursos_ids is not None:
        consulta = consulta.filter(paralelo__demanda__curso_id__in=cursos_ids)
    return list(consulta)


def horario_a_dict(horario):
    return {
        "id": horario.pk,
        "periodo_id": horario.periodo_id,
        "periodo": horario.periodo.codigo,
        "carrera_id": horario.carrera_id,
        "carrera": horario.carrera.nombre,
        "version": horario.version,
        "estado": horario.estado,
    }


def asignacion_a_dict(bloque):
    return {
        "id": bloque.pk,
        "horario_id": bloque.horario_id,
        "version": bloque.horario.version,
        "carrera_id": bloque.horario.carrera_id,
        "carrera": bloque.horario.carrera.nombre,
        "paralelo_id": bloque.paralelo_id,
        "paralelo": bloque.paralelo.codigo,
        "curso_id": bloque.paralelo.demanda.curso_id,
        "curso": bloque.paralelo.demanda.curso.nombre,
        "docente_id": bloque.docente_id,
        "docente": bloque.docente.nombres,
        "aula_id": bloque.recurso_id,
        "aula": bloque.recurso.codigo,
        "dia_semana": bloque.dia_semana,
        "dia": bloque.get_dia_semana_display(),
        "hora_inicio": bloque.hora_inicio.strftime("%H:%M"),
        "hora_fin": bloque.hora_fin.strftime("%H:%M"),
    }


def existe(modelo, pk):
    return pk is None or modelo.objects.filter(pk=pk).exists()


def referencias_validas(*, carrera_id, docente_id, paralelo_id, aula_id):
    faltantes = []
    if not existe(Carrera, carrera_id):
        faltantes.append("carrera")
    if not existe(Docente, docente_id):
        faltantes.append("docente")
    if not existe(Paralelo, paralelo_id):
        faltantes.append("paralelo")
    if not existe(Recurso, aula_id):
        faltantes.append("aula")
    return faltantes
