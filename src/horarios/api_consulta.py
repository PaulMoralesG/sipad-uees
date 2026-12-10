"""API JSON para consultar el horario publicado vigente (HU14 / SIPAD-129).

Un estudiante solo recibe su carrera y los cursos de su nivel (SIPAD-153).
"""
from django.http import JsonResponse
from django.views.decorators.http import require_GET

from disponibilidad.services import obtener_docente_usuario
from seguridad.permisos import ROLES_HORARIO_PUBLICADO, alcance_estudiante, tiene_rol

from .publicado import (
    asignacion_a_dict,
    asignaciones_publicadas,
    horario_a_dict,
    horarios_publicados_vigentes,
    periodo_con_publicado,
    referencias_validas,
)

def _entero(valor, nombre):
    if valor is None or str(valor).strip() == "":
        return None
    texto = str(valor).strip()
    if not texto.isascii() or not texto.isdecimal():
        raise ValueError(nombre)
    texto = texto.lstrip("0")
    if not texto or len(texto) > 19:
        raise ValueError(nombre)
    numero = int(texto)
    if numero > 2**63 - 1:
        raise ValueError(nombre)
    return numero


def _filtros(request):
    return {
        nombre: _entero(request.GET.get(nombre), nombre)
        for nombre in ("periodo", "carrera", "docente", "paralelo", "aula")
    }


@require_GET
def horario_publicado(request):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "Debes iniciar sesión."}, status=401)
    if not tiene_rol(request.user, ROLES_HORARIO_PUBLICADO):
        return JsonResponse({"error": "No tienes permiso para consultar el horario publicado."}, status=403)
    try:
        filtros = _filtros(request)
    except ValueError as exc:
        return JsonResponse({"error": f"Filtro inválido: {exc}."}, status=400)

    faltantes = referencias_validas(
        carrera_id=filtros["carrera"],
        docente_id=filtros["docente"],
        paralelo_id=filtros["paralelo"],
        aula_id=filtros["aula"],
    )
    if faltantes:
        return JsonResponse({"error": f"No se encontró: {', '.join(faltantes)}."}, status=404)

    alcance = alcance_estudiante(request.user)
    if alcance is not None:
        if not alcance.tiene_ficha:
            return JsonResponse(
                {
                    "periodo": None,
                    "horarios": [],
                    "asignaciones": [],
                    "total": 0,
                    "motivo": (
                        "Tu cuenta de estudiante no tiene carrera y nivel asignados. "
                        "Pide a Administración que registre tu ficha."
                    ),
                }
            )
        if filtros["carrera"] and filtros["carrera"] != alcance.carrera_id:
            return JsonResponse({"error": "Solo puedes consultar el horario de tu carrera."}, status=403)

    periodo = periodo_con_publicado(filtros["periodo"], carrera_id=alcance.carrera_id if alcance else None)
    if filtros["periodo"] and periodo is None:
        return JsonResponse({"error": "No se encontró el período."}, status=404)

    docente_id = filtros["docente"]
    if alcance is None and "docente" not in request.GET and request.user.groups.filter(name="Docente").exists():
        propio = obtener_docente_usuario(request.user)
        if propio is None:
            return JsonResponse(
                {
                    "periodo": None,
                    "horarios": [],
                    "asignaciones": [],
                    "total": 0,
                    "motivo": "Tu usuario no está vinculado a un docente. Indica el filtro docente.",
                }
            )
        docente_id = propio.pk

    if periodo is None:
        return JsonResponse(
            {
                "periodo": None,
                "horarios": [],
                "asignaciones": [],
                "total": 0,
                "motivo": "Todavía no hay un horario publicado.",
            }
        )

    carrera_id = alcance.carrera_id if alcance else filtros["carrera"]
    horarios = horarios_publicados_vigentes(periodo, carrera_id)
    bloques = asignaciones_publicadas(
        horarios,
        docente_id=docente_id,
        paralelo_id=filtros["paralelo"],
        aula_id=filtros["aula"],
        cursos_ids=alcance.cursos_ids if alcance else None,
    )
    respuesta = {
        "periodo": {"id": periodo.pk, "codigo": periodo.codigo},
        "horarios": [horario_a_dict(horario) for horario in horarios],
        "asignaciones": [asignacion_a_dict(bloque) for bloque in bloques],
        "total": len(bloques),
    }
    if alcance is not None:
        respuesta["alcance"] = {"carrera_id": alcance.carrera_id, "nivel": alcance.nivel}
    return JsonResponse(respuesta)
