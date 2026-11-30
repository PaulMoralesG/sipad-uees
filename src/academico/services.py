from django.db import transaction
from django.db.models.deletion import ProtectedError

from auditoria.services import registrar_auditoria

from .models import Campus, Carrera, Curso, Facultad, PlanEstudio


@transaction.atomic
def eliminar_campus(campus: Campus, usuario) -> tuple[bool, str]:
    try:
        cid, nombre = campus.id, campus.nombre
        campus.delete()
        registrar_auditoria(usuario, "campus", cid, "ELIMINAR", f"Eliminado campus {nombre}")
        return True, f"Campus '{nombre}' eliminado correctamente."
    except ProtectedError:
        return (
            False,
            f"No se puede eliminar el campus '{campus.nombre}' porque tiene registros asociados.",
        )


@transaction.atomic
def eliminar_facultad(facultad: Facultad, usuario) -> tuple[bool, str]:
    if facultad.carreras.exists():
        return (
            False,
            f"No se puede eliminar la facultad '{facultad.nombre}' porque tiene carreras asociadas.",
        )
    try:
        fid, nombre = facultad.id, facultad.nombre
        facultad.delete()
        registrar_auditoria(usuario, "facultad", fid, "ELIMINAR", f"Eliminada facultad {nombre}")
        return True, f"Facultad '{nombre}' eliminada correctamente."
    except ProtectedError:
        return (
            False,
            f"No se puede eliminar la facultad '{facultad.nombre}' porque tiene dependencias activas.",
        )


@transaction.atomic
def eliminar_carrera(carrera: Carrera, usuario) -> tuple[bool, str]:
    # Criterio de aceptación HU03: No se puede eliminar una carrera con planes de estudio asociados
    if carrera.planes.exists():
        total_planes = carrera.planes.count()
        return (
            False,
            f"No se puede eliminar la carrera '{carrera.nombre}' porque tiene {total_planes} plan(es) de estudio asociado(s).",
        )
    try:
        cid, nombre = carrera.id, carrera.nombre
        carrera.delete()
        registrar_auditoria(usuario, "carrera", cid, "ELIMINAR", f"Eliminada carrera {nombre}")
        return True, f"Carrera '{nombre}' eliminada correctamente."
    except ProtectedError:
        return (
            False,
            f"No se puede eliminar la carrera '{carrera.nombre}' porque tiene planes de estudio u oferta asociada.",
        )

@transaction.atomic
def eliminar_plan_estudio(plan: PlanEstudio, usuario) -> tuple[bool, str]:
    if plan.cursos.exists():
        total_cursos = plan.cursos.count()
        return (
            False,
            f"No se puede eliminar el plan '{plan.codigo}' porque tiene {total_cursos} curso(s) asociado(s).",
        )
    try:
        pid, codigo = plan.id, plan.codigo
        plan.delete()
        registrar_auditoria(usuario, "plan_estudio", pid, "ELIMINAR", f"Eliminado plan de estudio {codigo}")
        return True, f"Plan de estudio '{codigo}' eliminado correctamente."
    except ProtectedError:
        return (
            False,
            f"No se puede eliminar el plan '{plan.codigo}' porque tiene registros asociados.",
        )


@transaction.atomic
def eliminar_curso(curso: Curso, usuario) -> tuple[bool, str]:
    try:
        cid, codigo, nombre = curso.id, curso.codigo, curso.nombre
        curso.delete()
        registrar_auditoria(usuario, "curso", cid, "ELIMINAR", f"Eliminado curso {codigo} - {nombre}")
        return True, f"Curso '{codigo} - {nombre}' eliminado correctamente."
    except ProtectedError:
        return (
            False,
            f"No se puede eliminar el curso '{curso.codigo} - {curso.nombre}' porque tiene demanda, grupos o dependencias asociadas.",
        )
