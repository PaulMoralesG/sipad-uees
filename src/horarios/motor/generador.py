"""Motor de generación automática de propuestas de horario (HU10 / SIPAD-32).

Enfoque (SIPAD-47): Heurística constructiva con ordenamiento MRV / prioridad por
complejidad (horas semanales, cupo, escasez de docentes y aulas) + backtracking
acotado por paralelo con validación estricta de disponibilidad docente, capacidad
y tipo de aula, reglas de asignación (MAX_HORAS_CONTINUAS, PAUSA_MINIMA,
DURACION_HORA_ACADEMICA) y choques contra horarios Aprobados y Publicados vigentes
del mismo período (SIPAD-53 / SIPAD-54).
"""
from __future__ import annotations

from dataclasses import dataclass, field
import datetime as dt
import math
from typing import Optional

from django.db import transaction
from django.db.models import Max, Q

from academico.models import (
    Carrera,
    Docente,
    DocenteCurso,
    PeriodoAcademico,
    Recurso,
)
from auditoria.services import registrar_auditoria
from demanda.models import Demanda, Paralelo
from disponibilidad.models import DIAS, DisponibilidadDocente
from horarios.models import AsignacionHorario, Horario

from .choques import se_solapan
from .reglas import obtener_regla
from .validador import validar_choques_bloque


@dataclass
class BloqueCandidato:
    """Representa una sesión horaria a programar para un paralelo."""
    tipo_sesion: str  # "TEORIA", "PRACTICA", "LABORATORIO"
    tipo_uso_requerido: str
    duracion_minutos: int


@dataclass
class ParaleloNoAsignado:
    """Detalle de un paralelo que no pudo ser programado y su causa."""
    paralelo_id: int
    paralelo_codigo: str
    curso_codigo: str
    curso_nombre: str
    cupo: int
    causa: str


@dataclass
class ResultadoGeneracionHorario:
    """Resultado estructurado de la generación de una propuesta de horario."""
    horario: Horario
    total_paralelos: int
    paralelos_asignados: int
    porcentaje_asignacion: float
    no_asignados: list[ParaleloNoAsignado] = field(default_factory=list)
    asignaciones_creadas: int = 0


def _minutos_a_time(minutos_desde_medianoche: int) -> dt.time:
    horas, minutos = divmod(minutos_desde_medianoche, 60)
    return dt.time(horas, minutos)


def _time_a_minutos(valor: dt.time) -> int:
    return valor.hour * 60 + valor.minute


def _dividir_horas_en_bloques(
    horas: int,
    tipo_sesion: str,
    tipo_uso_requerido: str,
    duracion_hora_min: int,
    max_horas_continuas: int,
) -> list[BloqueCandidato]:
    """Divide las horas semanales de un componente en bloques continuos permitidos."""
    bloques: list[BloqueCandidato] = []
    restantes = horas
    limite = max(1, max_horas_continuas)
    while restantes > 0:
        tam = min(restantes, limite)
        bloques.append(
            BloqueCandidato(
                tipo_sesion=tipo_sesion,
                tipo_uso_requerido=tipo_uso_requerido,
                duracion_minutos=tam * duracion_hora_min,
            )
        )
        restantes -= tam
    return bloques


def _construir_bloques_curso(
    curso,
    duracion_hora_min: int,
    max_horas_continuas: int,
) -> list[BloqueCandidato]:
    """Descompone las horas de teoría, práctica y laboratorio del curso en sesiones."""
    bloques: list[BloqueCandidato] = []
    if curso.horas_teoria > 0:
        bloques.extend(
            _dividir_horas_en_bloques(
                curso.horas_teoria,
                "TEORIA",
                "Teoría",
                duracion_hora_min,
                max_horas_continuas,
            )
        )
    if curso.horas_practica > 0:
        bloques.extend(
            _dividir_horas_en_bloques(
                curso.horas_practica,
                "PRACTICA",
                "Teoría",
                duracion_hora_min,
                max_horas_continuas,
            )
        )
    if curso.horas_laboratorio > 0:
        bloques.extend(
            _dividir_horas_en_bloques(
                curso.horas_laboratorio,
                "LABORATORIO",
                "Laboratorio de cómputo",
                duracion_hora_min,
                max_horas_continuas,
            )
        )
    return bloques


def _cumple_reglas_continuidad_docente(
    *,
    docente_id: int,
    dia_semana: int,
    inicio_min: int,
    fin_min: int,
    asignaciones_existentes: list,
    max_horas_continuas: int,
    pausa_minima: int,
    duracion_hora_min: int,
) -> bool:
    """Verifica máximo de horas continuas y pausa mínima entre bloques del docente."""
    franjas_dia = [
        (_time_a_minutos(a.hora_inicio), _time_a_minutos(a.hora_fin))
        for a in asignaciones_existentes
        if a.docente_id == docente_id and a.dia_semana == dia_semana
    ]
    franjas_dia.append((inicio_min, fin_min))
    franjas_dia.sort(key=lambda x: x[0])

    max_minutos_continuos = max_horas_continuas * duracion_hora_min
    acumulado_continuo = franjas_dia[0][1] - franjas_dia[0][0]
    if acumulado_continuo > max_minutos_continuos:
        return False

    for idx in range(1, len(franjas_dia)):
        prev_ini, prev_fin = franjas_dia[idx - 1]
        act_ini, act_fin = franjas_dia[idx]
        brecha = act_ini - prev_fin
        if brecha == 0:
            acumulado_continuo += act_fin - act_ini
            if acumulado_continuo > max_minutos_continuos:
                return False
        else:
            if brecha < pausa_minima:
                return False
            acumulado_continuo = act_fin - act_ini
            if acumulado_continuo > max_minutos_continuos:
                return False
    return True


def _docente_tiene_disponibilidad(
    disponibilidades: list[DisponibilidadDocente],
    dia_semana: int,
    inicio_min: int,
    fin_min: int,
) -> bool:
    """Comprueba que el intervalo completo [inicio_min, fin_min] esté cubierto."""
    for disp in disponibilidades:
        if disp.dia_semana != dia_semana:
            continue
        d_ini = _time_a_minutos(disp.hora_inicio)
        d_fin = _time_a_minutos(disp.hora_fin)
        if d_ini <= inicio_min and fin_min <= d_fin:
            return True
    return False


def _inicios_candidatos(
    *,
    inicio_ventana: int,
    fin_ventana: int,
    duracion: int,
    paso_rejilla: int,
    pausa_minima: int,
    ocupadas_dia: list[tuple[int, int]],
) -> list[int]:
    """Devuelve, en orden ascendente, las horas de inicio (en minutos) a evaluar para un bloque.

    Además de la rejilla regular desde el inicio de la ventana, incluye los puntos donde
    una restricción deja de bloquear: el fin de cada clase ya ubicada ese día (clases
    contiguas u otro docente/aula), ese fin más la pausa mínima, y sus simétricos antes
    del inicio de cada clase, más el último inicio que cabe en la ventana. La hora factible
    más temprana siempre pertenece a este conjunto, aunque no esté alineada con la rejilla
    (p. ej. 07:57 con sesiones de 45 min y pausa de 12 a partir de las 07:00).
    """
    ultimo_inicio = fin_ventana - duracion
    if ultimo_inicio < inicio_ventana:
        return []
    candidatos = set(range(inicio_ventana, ultimo_inicio + 1, max(1, paso_rejilla)))
    candidatos.update((inicio_ventana, ultimo_inicio))
    # Con pausa 0, cualquier hueco > 0 ya cuenta como pausa: el primer minuto válido es fin + 1.
    separacion = max(1, pausa_minima)
    for ini, fin in ocupadas_dia:
        candidatos.update((
            fin,
            fin + pausa_minima,
            fin + separacion,
            ini - duracion,
            ini - duracion - pausa_minima,
            ini - duracion - separacion,
        ))
    return sorted(t for t in candidatos if inicio_ventana <= t <= ultimo_inicio)


def _recursos_compatibles_para_bloque(
    recursos_campus: list[Recurso],
    cupo: int,
    tipo_uso_requerido: str,
) -> list[Recurso]:
    """Filtra recursos del campus por capacidad y tipo de uso, ordenados por ajuste óptimo."""
    compatibles = []
    tipo_objetivo = tipo_uso_requerido.strip().casefold()
    for recurso in recursos_campus:
        if recurso.capacidad < cupo:
            continue
        tipos = {t.nombre.strip().casefold() for t in recurso.tipos_uso.all()}
        if tipo_objetivo in tipos:
            compatibles.append(recurso)
    # Best-fit: prioriza el aula con menor capacidad suficiente para no desperdiciar aulas grandes
    compatibles.sort(key=lambda r: (r.capacidad, r.codigo))
    return compatibles


def _diagnostico_no_asignacion(
    *,
    paralelo: Paralelo,
    bloques: list[BloqueCandidato],
    docentes_habilitados: list[Docente],
    disponibilidades_por_docente: dict[int, list[DisponibilidadDocente]],
    recursos_campus: list[Recurso],
    jornada,
    carga_actual_docente: dict[int, int],
    horas_requeridas: int,
    asignaciones_vigentes: list,
    max_horas_continuas: int,
    pausa_minima: int,
    duracion_hora_min: int,
) -> str:
    """Determina la causa específica por la cual no se pudo programar un paralelo."""
    if not bloques:
        return "El curso no tiene horas académicas configuradas."

    # 1. Verificar disponibilidad de aulas por capacidad y tipo de uso
    for bloque in bloques:
        aulas_tipo = [
            r for r in recursos_campus
            if any(
                t.nombre.strip().casefold() == bloque.tipo_uso_requerido.strip().casefold()
                for t in r.tipos_uso.all()
            )
        ]
        if not aulas_tipo:
            return (
                f"No existe aula en el campus {paralelo.demanda.campus.nombre} "
                f"con tipo de uso '{bloque.tipo_uso_requerido}'."
            )
        aulas_capacidad = [r for r in aulas_tipo if r.capacidad >= paralelo.cupo]
        if not aulas_capacidad:
            max_cap = max(r.capacidad for r in aulas_tipo)
            return (
                f"Capacidad insuficiente de aula de tipo '{bloque.tipo_uso_requerido}': "
                f"el paralelo requiere {paralelo.cupo} cupos y la máxima capacidad disponible es {max_cap}."
            )

    # 2. Verificar docentes habilitados en el campus
    if not docentes_habilitados:
        return (
            f"No hay docentes habilitados para el curso {paralelo.demanda.curso.codigo} "
            f"en el campus {paralelo.demanda.campus.nombre}."
        )

    # 3. Verificar carga horaria máxima de los docentes habilitados
    docentes_con_carga = [
        d for d in docentes_habilitados
        if carga_actual_docente.get(d.id, 0) + horas_requeridas <= d.carga_maxima
    ]
    if not docentes_con_carga:
        return (
            f"Los docentes habilitados para {paralelo.demanda.curso.codigo} exceden "
            f"su carga máxima semanal ({horas_requeridas}h requeridas)."
        )

    # 4. Verificar disponibilidad horaria dentro de la jornada
    j_ini = _time_a_minutos(jornada.hora_inicio)
    j_fin = _time_a_minutos(jornada.hora_fin)
    hay_disp_en_jornada = False
    for d in docentes_con_carga:
        for disp in disponibilidades_por_docente.get(d.id, []):
            ini = max(_time_a_minutos(disp.hora_inicio), j_ini)
            fin = min(_time_a_minutos(disp.hora_fin), j_fin)
            if fin - ini >= min(b.duracion_minutos for b in bloques):
                hay_disp_en_jornada = True
                break
        if hay_disp_en_jornada:
            break

    if not hay_disp_en_jornada:
        return (
            f"Ningún docente habilitado tiene disponibilidad horaria dentro de la jornada "
            f"{jornada.nombre} ({jornada.hora_inicio:%H:%M}–{jornada.hora_fin:%H:%M})."
        )

    # 5. Si existen recursos, docentes y disponibilidad, el bloqueo proviene de choques o reglas
    return (
        f"Conflicto de ocupación (choques de docente/aula en horarios vigentes o reglas de "
        f"continuidad/pausa de {max_horas_continuas}h máx. / {pausa_minima} min) "
        f"en todas las franjas disponibles de la jornada {jornada.nombre}."
    )


@transaction.atomic
def generar_propuesta_horario(
    *,
    periodo: PeriodoAcademico,
    carrera: Carrera,
    usuario=None,
    observacion: str = "",
) -> ResultadoGeneracionHorario:
    """Genera una nueva versión de propuesta de horario en estado 'Borrador' (HU10 / SIPAD-32).

    Cumple con:
    - Criterio 1 (SIPAD-32): Asigna docente, aula, día y hora respetando disponibilidad
      docente, capacidad y tipo de aula, carga máxima y reglas de asignación activas.
    - Criterio 2 (SIPAD-32): Calcula porcentaje de paralelos asignados y lista los no
      asignados con su causa explícita.
    - Criterio PO (SIPAD-53 / SIPAD-54): Crea siempre el horario en estado 'Borrador' con
      versionamiento incremental por (período, carrera) y valida choques contra horarios
      'Aprobado' y 'Publicado' vigentes del mismo período.
    """
    from horarios.services import _horarios_vigentes

    # Bloqueo a nivel de período para garantizar consistencia de versiones y choques
    PeriodoAcademico.objects.select_for_update().get(pk=periodo.pk)

    ultima_version = (
        Horario.objects.filter(periodo=periodo, carrera=carrera)
        .aggregate(max_v=Max("version"))["max_v"]
        or 0
    )
    nueva_version = ultima_version + 1

    # Reglas configurables del motor (SIPAD-51) con precedencia Carrera+Período > Carrera > Período > General
    duracion_hora_min = max(
        1,
        int(obtener_regla("DURACION_HORA_ACADEMICA", periodo=periodo, carrera=carrera, default=60)),
    )
    max_horas_continuas = max(
        1,
        int(obtener_regla("MAX_HORAS_CONTINUAS", periodo=periodo, carrera=carrera, default=4)),
    )
    pausa_minima = max(
        0,
        int(obtener_regla("PAUSA_MINIMA", periodo=periodo, carrera=carrera, default=15)),
    )

    # Rejilla regular de exploración (se conserva la de versiones anteriores); los puntos
    # no alineados (fin de clase + pausa, etc.) los agrega _inicios_candidatos.
    paso_rejilla = max(
        5,
        math.gcd(duracion_hora_min, pausa_minima) if pausa_minima > 0 else duracion_hora_min,
    )

    # Cargar demanda y paralelos de la carrera en el período
    paralelos = list(
        Paralelo.objects.select_related(
            "demanda",
            "demanda__curso",
            "demanda__jornada",
            "demanda__campus",
        )
        .filter(demanda__periodo=periodo, demanda__carrera=carrera)
        .order_by("demanda__curso__codigo", "codigo")
    )

    # Cargar asignaciones vigentes (Aprobadas y Publicadas) del mismo período (SIPAD-54)
    horarios_vigentes_qs = _horarios_vigentes(periodo.pk)
    asignaciones_vigentes = list(
        AsignacionHorario.objects.select_related("horario", "paralelo__demanda__curso")
        .filter(horario_id__in=horarios_vigentes_qs)
    )

    # Calcular carga actual de docentes considerando horarios vigentes de otras carreras
    # (y de la misma carrera si hubiese una versión vigente distinta al nuevo borrador)
    carga_docente: dict[int, int] = {}
    for asig in asignaciones_vigentes:
        if asig.horario.carrera_id == carrera.pk:
            continue
        mins = _time_a_minutos(asig.hora_fin) - _time_a_minutos(asig.hora_inicio)
        horas_bloque = max(1, round(mins / duracion_hora_min))
        carga_docente[asig.docente_id] = carga_docente.get(asig.docente_id, 0) + horas_bloque

    # Pre-cargar docentes habilitados, disponibilidades y recursos por campus
    curso_ids = {p.demanda.curso_id for p in paralelos}
    campus_ids = {p.demanda.campus_id for p in paralelos}

    docentes_cursos = list(
        DocenteCurso.objects.select_related("docente")
        .prefetch_related("docente__campus")
        .filter(curso_id__in=curso_ids)
        .order_by("prioridad", "docente__nombres")
    )
    docentes_por_curso: dict[int, list[tuple[int, Docente]]] = {}
    docente_ids: set[int] = set()
    for dc in docentes_cursos:
        docentes_por_curso.setdefault(dc.curso_id, []).append((dc.prioridad, dc.docente))
        docente_ids.add(dc.docente_id)

    disponibilidades = list(
        DisponibilidadDocente.objects.filter(periodo=periodo, docente_id__in=docente_ids)
        .order_by("dia_semana", "hora_inicio")
    )
    disponibilidades_por_docente: dict[int, list[DisponibilidadDocente]] = {}
    for disp in disponibilidades:
        disponibilidades_por_docente.setdefault(disp.docente_id, []).append(disp)

    recursos = list(
        Recurso.objects.prefetch_related("tipos_uso")
        .filter(campus_id__in=campus_ids)
        .order_by("capacidad", "codigo")
    )
    recursos_por_campus: dict[int, list[Recurso]] = {}
    for rec in recursos:
        recursos_por_campus.setdefault(rec.campus_id, []).append(rec)

    # Heurística MRV (Minimum Remaining Values) / ordenamiento por restricción:
    # 1. Paralelos que requieren laboratorio primero (recursos más escasos)
    # 2. Mayor cupo (menos aulas disponibles)
    # 3. Menor cantidad de docentes habilitados
    # 4. Mayor total de horas semanales
    def _clave_prioridad_paralelo(par: Paralelo):
        curso = par.demanda.curso
        docentes_validos = [
            d for _, d in docentes_por_curso.get(curso.id, [])
            if par.demanda.campus_id in {c.id for c in d.campus.all()}
        ]
        return (
            0 if curso.horas_laboratorio > 0 else 1,
            -par.cupo,
            len(docentes_validos),
            -curso.total_horas,
            curso.codigo,
            par.codigo,
        )

    paralelos_ordenados = sorted(paralelos, key=_clave_prioridad_paralelo)

    horario_borrador = Horario.objects.create(
        periodo=periodo,
        carrera=carrera,
        version=nueva_version,
        estado="Borrador",
        observacion=observacion or "Propuesta generada automáticamente por el motor SIPAD.",
    )

    # Pool acumulado de asignaciones para validación de choques (vigentes + este borrador)
    pool_asignaciones: list[AsignacionHorario] = list(asignaciones_vigentes)
    asignaciones_nuevas: list[AsignacionHorario] = []
    no_asignados: list[ParaleloNoAsignado] = []
    paralelos_asignados = 0

    for paralelo in paralelos_ordenados:
        demanda = paralelo.demanda
        curso = demanda.curso
        jornada = demanda.jornada
        bloques = _construir_bloques_curso(curso, duracion_hora_min, max_horas_continuas)
        horas_requeridas = curso.total_horas

        recursos_campus = recursos_por_campus.get(demanda.campus_id, [])
        docentes_candidatos = [
            (prio, d)
            for prio, d in docentes_por_curso.get(curso.id, [])
            if demanda.campus_id in {c.id for c in d.campus.all()}
        ]
        docentes_habilitados_lista = [d for _, d in docentes_candidatos]

        # Ordenar docentes por prioridad académica y menor carga acumulada (balanceo)
        docentes_candidatos.sort(
            key=lambda item: (item[0], carga_docente.get(item[1].id, 0), item[1].nombres)
        )

        asignacion_completa_paralelo: Optional[list[AsignacionHorario]] = None

        if bloques and docentes_candidatos and recursos_campus:
            j_ini_min = _time_a_minutos(jornada.hora_inicio)
            j_fin_min = _time_a_minutos(jornada.hora_fin)

            for _, docente in docentes_candidatos:
                if carga_docente.get(docente.id, 0) + horas_requeridas > docente.carga_maxima:
                    continue

                disps_docente = disponibilidades_por_docente.get(docente.id, [])
                if not disps_docente:
                    continue

                # Backtracking para ubicar todos los bloques del paralelo con este docente
                solucion_parcial: list[AsignacionHorario] = []

                def _ubicar_bloque(indice_bloque: int) -> bool:
                    if indice_bloque >= len(bloques):
                        return True

                    bloque = bloques[indice_bloque]
                    aulas_compatibles = _recursos_compatibles_para_bloque(
                        recursos_campus, paralelo.cupo, bloque.tipo_uso_requerido
                    )
                    if not aulas_compatibles:
                        return False

                    dias_usados_paralelo = {a.dia_semana for a in solucion_parcial}
                    # Preferir días distintos para distribuir sesiones en la semana
                    dias_ordenados = sorted(
                        [codigo for codigo, _ in DIAS],
                        key=lambda d_cod: (1 if d_cod in dias_usados_paralelo else 0, d_cod),
                    )

                    pool_actual = pool_asignaciones + solucion_parcial

                    for dia in dias_ordenados:
                        disps_dia = [d for d in disps_docente if d.dia_semana == dia]
                        if not disps_dia:
                            continue

                        for disp in disps_dia:
                            inicio_ventana = max(_time_a_minutos(disp.hora_inicio), j_ini_min)
                            fin_ventana = min(_time_a_minutos(disp.hora_fin), j_fin_min)
                            if fin_ventana - inicio_ventana < bloque.duracion_minutos:
                                continue

                            ocupadas_dia = [
                                (_time_a_minutos(a.hora_inicio), _time_a_minutos(a.hora_fin))
                                for a in pool_actual
                                if a.dia_semana == dia
                            ]
                            for t_ini in _inicios_candidatos(
                                inicio_ventana=inicio_ventana,
                                fin_ventana=fin_ventana,
                                duracion=bloque.duracion_minutos,
                                paso_rejilla=paso_rejilla,
                                pausa_minima=pausa_minima,
                                ocupadas_dia=ocupadas_dia,
                            ):
                                t_fin = t_ini + bloque.duracion_minutos
                                h_ini = _minutos_a_time(t_ini)
                                h_fin = _minutos_a_time(t_fin)

                                if not _docente_tiene_disponibilidad(disps_docente, dia, t_ini, t_fin):
                                    continue

                                if not _cumple_reglas_continuidad_docente(
                                    docente_id=docente.id,
                                    dia_semana=dia,
                                    inicio_min=t_ini,
                                    fin_min=t_fin,
                                    asignaciones_existentes=pool_actual,
                                    max_horas_continuas=max_horas_continuas,
                                    pausa_minima=pausa_minima,
                                    duracion_hora_min=duracion_hora_min,
                                ):
                                    continue

                                for aula in aulas_compatibles:
                                    conflictos = validar_choques_bloque(
                                        docente_id=docente.id,
                                        recurso_id=aula.id,
                                        paralelo_id=paralelo.id,
                                        dia_semana=dia,
                                        hora_inicio=h_ini,
                                        hora_fin=h_fin,
                                        asignaciones_existentes=pool_actual,
                                    )
                                    if conflictos:
                                        continue

                                    candidata = AsignacionHorario(
                                        horario=horario_borrador,
                                        paralelo=paralelo,
                                        docente=docente,
                                        recurso=aula,
                                        dia_semana=dia,
                                        hora_inicio=h_ini,
                                        hora_fin=h_fin,
                                    )
                                    solucion_parcial.append(candidata)
                                    if _ubicar_bloque(indice_bloque + 1):
                                        return True
                                    solucion_parcial.pop()
                    return False

                if _ubicar_bloque(0):
                    asignacion_completa_paralelo = solucion_parcial
                    carga_docente[docente.id] = carga_docente.get(docente.id, 0) + horas_requeridas
                    break

        if asignacion_completa_paralelo:
            for item in asignacion_completa_paralelo:
                item.save()
                asignaciones_nuevas.append(item)
                pool_asignaciones.append(item)
            paralelos_asignados += 1
        else:
            causa = _diagnostico_no_asignacion(
                paralelo=paralelo,
                bloques=bloques,
                docentes_habilitados=docentes_habilitados_lista,
                disponibilidades_por_docente=disponibilidades_por_docente,
                recursos_campus=recursos_campus,
                jornada=jornada,
                carga_actual_docente=carga_docente,
                horas_requeridas=horas_requeridas,
                asignaciones_vigentes=asignaciones_vigentes,
                max_horas_continuas=max_horas_continuas,
                pausa_minima=pausa_minima,
                duracion_hora_min=duracion_hora_min,
            )
            no_asignados.append(
                ParaleloNoAsignado(
                    paralelo_id=paralelo.id,
                    paralelo_codigo=paralelo.codigo,
                    curso_codigo=curso.codigo,
                    curso_nombre=curso.nombre,
                    cupo=paralelo.cupo,
                    causa=causa,
                )
            )

    total_paralelos = len(paralelos)
    porcentaje = round((paralelos_asignados / total_paralelos) * 100, 2) if total_paralelos > 0 else 0.0

    # Actualizar observación con el resumen de cobertura generado
    resumen_obs = (
        f"Propuesta v{nueva_version} (Borrador): {paralelos_asignados}/{total_paralelos} "
        f"paralelos asignados ({porcentaje:.2f}%)."
    )
    if no_asignados:
        detalle_no_asig = "; ".join(
            f"{na.curso_codigo}-{na.paralelo_codigo}: {na.causa}" for na in no_asignados
        )
        resumen_obs += f" No asignados: {detalle_no_asig}"
    if observacion:
        resumen_obs = f"{observacion.strip()} | {resumen_obs}"

    horario_borrador.observacion = resumen_obs
    horario_borrador.save(update_fields=["observacion"])

    if usuario is not None:
        registrar_auditoria(
            usuario,
            "horario",
            horario_borrador.pk,
            "CREAR",
            f"Generada propuesta de horario {carrera.codigo} ({periodo.codigo}) v{nueva_version} en Borrador: "
            f"{paralelos_asignados}/{total_paralelos} paralelos ({porcentaje:.2f}%).",
        )

    return ResultadoGeneracionHorario(
        horario=horario_borrador,
        total_paralelos=total_paralelos,
        paralelos_asignados=paralelos_asignados,
        porcentaje_asignacion=porcentaje,
        no_asignados=no_asignados,
        asignaciones_creadas=len(asignaciones_nuevas),
    )
