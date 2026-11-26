from django.db.models.deletion import ProtectedError
from auditoria.models import Auditoria
from .models import Campus, Facultad, Carrera, PlanEstudio, Curso


def registrar_auditoria(usuario, tabla: str, registro_id: int, accion: str, detalle: str):
    if usuario and usuario.is_authenticated:
        Auditoria.objects.create(
            usuario=usuario,
            tabla_afectada=tabla,
            registro_id=registro_id,
            accion=accion,
            detalle=detalle,
        )


def eliminar_campus(campus: Campus, usuario) -> tuple[bool, str]:
    if campus.facultades.exists():
        return (
            False,
            f"No se puede eliminar el campus '{campus.nombre}' porque tiene facultades asociadas.",
        )
    try:
        cid, nombre = campus.id, campus.nombre
        campus.delete()
        registrar_auditoria(usuario, "campus", cid, "DELETE", f"Eliminado campus {nombre}")
        return True, f"Campus '{nombre}' eliminado correctamente."
    except ProtectedError:
        return (
            False,
            f"No se puede eliminar el campus '{campus.nombre}' porque tiene registros asociados.",
        )


def eliminar_facultad(facultad: Facultad, usuario) -> tuple[bool, str]:
    if facultad.carreras.exists():
        return (
            False,
            f"No se puede eliminar la facultad '{facultad.nombre}' porque tiene carreras asociadas.",
        )
    try:
        fid, nombre = facultad.id, facultad.nombre
        facultad.delete()
        registrar_auditoria(usuario, "facultad", fid, "DELETE", f"Eliminada facultad {nombre}")
        return True, f"Facultad '{nombre}' eliminada correctamente."
    except ProtectedError:
        return (
            False,
            f"No se puede eliminar la facultad '{facultad.nombre}' porque tiene dependencias activas.",
        )


def eliminar_carrera(carrera: Carrera, usuario) -> tuple[bool, str]:
    # Criterio de aceptación HU03: No se puede eliminar una carrera con planes de estudio asociados
    if carrera.planes_estudio.exists():
        total_planes = carrera.planes_estudio.count()
        return (
            False,
            f"No se puede eliminar la carrera '{carrera.nombre}' porque tiene {total_planes} plan(es) de estudio asociado(s).",
        )
    try:
        cid, nombre = carrera.id, carrera.nombre
        carrera.delete()
        registrar_auditoria(usuario, "carrera", cid, "DELETE", f"Eliminada carrera {nombre}")
        return True, f"Carrera '{nombre}' eliminada correctamente."
    except ProtectedError:
        return (
            False,
            f"No se puede eliminar la carrera '{carrera.nombre}' porque tiene planes de estudio u oferta asociada.",
        )

def eliminar_plan_estudio(plan: PlanEstudio, usuario) -> tuple[bool, str]:
    if plan.cursos.exists():
        total_cursos = plan.cursos.count()
        return (
            False,
            f"No se puede eliminar el plan '{plan.nombre}' porque tiene {total_cursos} curso(s) asociado(s).",
        )
    try:
        pid, nombre = plan.id, plan.nombre
        plan.delete()
        registrar_auditoria(usuario, "plan_estudio", pid, "DELETE", f"Eliminado plan de estudio {nombre}")
        return True, f"Plan de estudio '{nombre}' eliminado correctamente."
    except ProtectedError:
        return (
            False,
            f"No se puede eliminar el plan '{plan.nombre}' porque tiene registros asociados.",
        )


def eliminar_curso(curso: Curso, usuario) -> tuple[bool, str]:
    try:
        cid, codigo, nombre = curso.id, curso.codigo, curso.nombre
        curso.delete()
        registrar_auditoria(usuario, "curso", cid, "DELETE", f"Eliminado curso {codigo} - {nombre}")
        return True, f"Curso '{codigo} - {nombre}' eliminado correctamente."
    except ProtectedError:
        return (
            False,
            f"No se puede eliminar el curso '{curso.codigo} - {curso.nombre}' porque tiene demanda, grupos o dependencias asociadas.",
        )    