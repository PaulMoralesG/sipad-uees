"""Consulta del horario publicado (HU14 / SIPAD-130).

Reúne en un solo lugar qué horario Publicado está vigente y cómo se filtra, para que
la pantalla «Mi horario» y la futura API de consulta (SIPAD-129) usen la misma regla.
"""
from disponibilidad.services import obtener_docente_usuario

from .calendario import armar_semana, niveles_por_curso
from .models import AsignacionHorario, Horario


def periodo_publicado():
    """Período más reciente que tiene algún horario Publicado, o None."""
    ultimo = (
        Horario.objects.filter(estado="Publicado")
        .select_related("periodo")
        .order_by("-periodo__fecha_inicio", "-pk")
        .first()
    )
    return ultimo.periodo if ultimo else None


def horarios_publicados(periodo):
    """Última versión Publicada de cada carrera del período, ordenadas por carrera."""
    vigentes = {}
    publicados = Horario.objects.filter(periodo=periodo, estado="Publicado").select_related("carrera")
    for horario in publicados.order_by("carrera__nombre", "-version"):
        vigentes.setdefault(horario.carrera_id, horario)
    return list(vigentes.values())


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
    """Aplica los filtros de la pantalla y devuelve todo lo que necesita mostrar."""
    periodo = periodo_publicado()
    if periodo is None:
        return {"periodo": None, "horarios": [], "horario": None}

    horarios = horarios_publicados(periodo)
    docente_propio = obtener_docente_usuario(usuario)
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
    paralelos = sorted({b.paralelo.codigo for b in bloques})
    docentes = sorted({(b.docente_id, b.docente.nombres) for b in bloques}, key=lambda d: d[1])

    aulas = sorted({(b.recurso_id, b.recurso.codigo) for b in bloques}, key=lambda a: a[1])

    nivel = _entero(parametros.get("nivel"))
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
