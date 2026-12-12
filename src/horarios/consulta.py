"""Consulta del horario publicado (HU14 / SIPAD-130).

Reúne en un solo lugar qué horario Publicado está vigente y cómo se filtra, para que
la pantalla «Mi horario» y la API de consulta (SIPAD-129) usen la misma regla.
"""
from disponibilidad.services import obtener_docente_usuario
from seguridad.permisos import alcance_estudiante

from .calendario import armar_semana, niveles_por_curso
from .models import AsignacionHorario
from .publicado import horarios_publicados_vigentes, periodo_con_publicado


def periodo_publicado(carrera_id=None):
    """Período más reciente que tiene algún horario Publicado, o None (misma regla que la API SIPAD-129).

    Para un estudiante se busca el último período con Publicado de su carrera (SIPAD-153).
    """
    return periodo_con_publicado(carrera_id=carrera_id)


def horarios_publicados(periodo):
    """Horario Publicado vigente de cada carrera del período, ordenado por nombre de carrera.

    La vigencia viene de ``publicado.horarios_publicados_vigentes`` (SIPAD-129), la misma de la API y del motor.
    """
    return sorted(horarios_publicados_vigentes(periodo), key=lambda h: h.carrera.nombre)


def bloques_de(horario):
    return list(
        AsignacionHorario.objects.filter(horario=horario)
        .select_related("paralelo__demanda__curso", "docente", "recurso")
        .order_by("dia_semana", "hora_inicio", "paralelo__demanda__curso__codigo", "paralelo__codigo")
    )


def _entero(valor):
    valor = (valor or "").strip()
    return int(valor) if valor.isdecimal() else None


def consultar(usuario, parametros):
    """Aplica los filtros de la pantalla y devuelve todo lo que necesita mostrar.

    Un estudiante (SIPAD-153) solo ve su carrera y los cursos de su nivel: la carrera y
    el nivel pedidos en la URL se ignoran, y sin ficha no ve ningún horario.
    """
    alcance = alcance_estudiante(usuario)
    vacio = {"periodo": None, "horarios": [], "horario": None, "alcance": alcance}
    if alcance is not None and not alcance.tiene_ficha:
        return {**vacio, "sin_ficha": True}

    periodo = periodo_publicado(alcance.carrera_id if alcance else None)
    if periodo is None:
        return vacio

    horarios = horarios_publicados(periodo)
    if alcance is not None:
        horarios = [h for h in horarios if h.carrera_id == alcance.carrera_id]
        if not horarios:
            return vacio
    docente_propio = obtener_docente_usuario(usuario) if alcance is None else None
    por_id = {h.carrera_id: h for h in horarios}
    bloques_por_horario = {h.pk: bloques_de(h) for h in horarios}

    carrera_id = _entero(parametros.get("carrera"))
    if carrera_id not in por_id:
        # Un docente abre la carrera donde da clase; los demás, la primera de la lista.
        propia = next(
            (
                h.carrera_id for h in horarios
                if docente_propio and any(b.docente_id == docente_propio.pk for b in bloques_por_horario[h.pk])
            ),
            None,
        )
        carrera_id = propia or horarios[0].carrera_id
    horario = por_id[carrera_id]
    bloques = bloques_por_horario[horario.pk]

    por_curso = niveles_por_curso(horario.carrera)
    niveles = sorted({n for grupo in por_curso.values() for n in grupo})
    if alcance is not None:
        # Las opciones de paralelo, docente y aula salen solo de las clases de su nivel.
        bloques = [b for b in bloques if b.paralelo.demanda.curso_id in alcance.cursos_ids]
        niveles = [alcance.nivel]
    paralelos = sorted({b.paralelo.codigo for b in bloques})
    docentes = sorted({(b.docente_id, b.docente.nombres) for b in bloques}, key=lambda d: d[1])

    aulas = sorted({(b.recurso_id, b.recurso.codigo) for b in bloques}, key=lambda a: a[1])

    nivel = alcance.nivel if alcance is not None else _entero(parametros.get("nivel"))
    nivel = nivel if nivel in niveles else None
    paralelo = parametros.get("paralelo", "")
    paralelo = paralelo if paralelo in paralelos else ""
    if "docente" in parametros:
        docente_id = _entero(parametros.get("docente"))
    else:
        # Sin elegir, un docente ve su propio horario; «Todos» llega como docente vacío.
        docente_id = docente_propio.pk if docente_propio else None
    if docente_id not in {d[0] for d in docentes}:
        docente_id = None

    aula_id = _entero(parametros.get("aula"))
    if aula_id not in {a[0] for a in aulas}:
        aula_id = None

    visibles = [
        b for b in bloques
        if (nivel is None or nivel in por_curso.get(b.paralelo.demanda.curso_id, ()))
        and (not paralelo or b.paralelo.codigo == paralelo)
        and (docente_id is None or b.docente_id == docente_id)
        and (aula_id is None or b.recurso_id == aula_id)
    ]
    for bloque in visibles:
        bloque.tiene_choque = False

    return {
        "alcance": alcance,
        "periodo": periodo,
        "horarios": horarios,
        "horario": horario,
        "niveles": niveles,
        "nivel": nivel,
        "paralelos": paralelos,
        "paralelo": paralelo,
        "docentes": docentes,
        "docente_id": docente_id,
        "aulas": aulas,
        "aula_id": aula_id,
        "total_bloques": len(visibles),
        **armar_semana(visibles),
    }
