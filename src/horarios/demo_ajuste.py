"""Datos de demostración del ajuste de horario (SIPAD-149).

El catálogo nuevo usa códigos DEMO y no modifica carreras, períodos ni aulas
reales. Además completa la disponibilidad dentro de la jornada y genera, una
sola vez, un Borrador con bloques para cada carrera de demostración que todavía
no lo tenga. Así la base de Render queda lista para la demo sin duplicar
versiones en cada despliegue.
"""
from datetime import date, time

from django.db import transaction

from academico.models import (
    Campus,
    Carrera,
    Curso,
    Departamento,
    Docente,
    DocenteCurso,
    Facultad,
    Franja,
    Institucion,
    Jornada,
    PeriodoAcademico,
    Recurso,
    TipoUso,
)
from demanda.models import Demanda, Paralelo
from disponibilidad.models import DisponibilidadDocente

from .models import Horario
from .motor.choques import detectar_choques_horario
from .motor.generador import generar_propuesta_horario

MARCADOR = "SIPAD-149"
PERIODO_DEMO = "2027-2-DEMO"
CARRERAS_DEMO = (
    ("DEMO-TI", "Tecnologías de la Información DEMO", "DEMO-TI101", "Fundamentos de TI", "0990000149", "Ana Demo TI", "DEMO-A-TI"),
    ("DEMO-ISW", "Ingeniería de Software DEMO", "DEMO-ISW101", "Programación DEMO", "0990000150", "Luis Demo ISW", "DEMO-A-ISW"),
    ("DEMO-ICD", "Ciencia de Datos DEMO", "DEMO-ICD101", "Estadística DEMO", "0990000151", "Elena Demo ICD", "DEMO-A-ICD"),
)


def _minutos(valor):
    return valor.hour * 60 + valor.minute


def es_periodo_de_demostracion(periodo):
    return "demo" in periodo.codigo.casefold().replace("-", " ").split()


def borrador_con_bloques_sin_choques(periodo, carrera):
    """Borrador de la demo que ya se puede mostrar en el ajuste."""
    horarios = Horario.objects.filter(periodo=periodo, carrera=carrera, estado="Borrador")
    for horario in horarios:
        if not horario.asignaciones.exists():
            continue
        if not detectar_choques_horario(horario, incluir_vigentes_periodo=True):
            return horario
    return None


def asegurar_disponibilidad_en_jornada(docente, periodo, jornada):
    """Agrega lunes a viernes dentro de la jornada si el docente no los cubre.

    No borra la disponibilidad que ya tenía fuera de la jornada.
    """
    franjas = DisponibilidadDocente.objects.filter(
        docente=docente, periodo=periodo, dia_semana__in=range(1, 6),
        hora_inicio__lt=jornada.hora_fin, hora_fin__gt=jornada.hora_inicio,
    ).order_by("dia_semana", "hora_inicio")
    por_dia = {dia: [] for dia in range(1, 6)}
    for franja in franjas:
        por_dia[franja.dia_semana].append((
            max(franja.hora_inicio, jornada.hora_inicio),
            min(franja.hora_fin, jornada.hora_fin),
        ))

    for dia, existentes in por_dia.items():
        if any(_minutos(fin) - _minutos(inicio) >= 120 for inicio, fin in existentes):
            continue
        inicio_libre = jornada.hora_inicio
        for inicio, fin in [*existentes, (jornada.hora_fin, jornada.hora_fin)]:
            if _minutos(inicio) - _minutos(inicio_libre) >= 120:
                DisponibilidadDocente.objects.get_or_create(
                    docente=docente, periodo=periodo, dia_semana=dia,
                    hora_inicio=inicio_libre, hora_fin=inicio,
                )
                break
            inicio_libre = max(inicio_libre, fin)


def _docentes_de(periodo, carrera):
    cursos = Demanda.objects.filter(periodo=periodo, carrera=carrera).values_list("curso_id", flat=True)
    return Docente.objects.filter(cursos__in=cursos).distinct()


def asegurar_borrador_demo(periodo, carrera):
    """Deja un Borrador con bloques y cero choques, o no genera otra versión vacía."""
    if not es_periodo_de_demostracion(periodo):
        return "omitido"
    if not Demanda.objects.filter(periodo=periodo, carrera=carrera).exists():
        return "sin-demanda"
    if borrador_con_bloques_sin_choques(periodo, carrera):
        return "listo"
    if Horario.objects.filter(periodo=periodo, carrera=carrera, observacion__contains=MARCADOR).exists():
        return "ya-intentado"
    jornadas = Jornada.objects.filter(
        pk__in=Demanda.objects.filter(periodo=periodo, carrera=carrera).values("jornada_id")
    )
    for docente in _docentes_de(periodo, carrera):
        for jornada in jornadas:
            asegurar_disponibilidad_en_jornada(docente, periodo, jornada)
    resultado = generar_propuesta_horario(
        periodo=periodo,
        carrera=carrera,
        observacion=f"{MARCADOR}: propuesta de demostración con disponibilidad dentro de la jornada.",
    )
    if borrador_con_bloques_sin_choques(periodo, carrera) is not None:
        return "generado"
    return "vacio" if resultado.asignaciones_creadas == 0 else "con-choques"


def _base():
    institucion, _ = Institucion.objects.get_or_create(
        nombre="Universidad de Especialidades Espíritu Santo",
        defaults={"ruc": "0991313125001"},
    )
    facultad, _ = Facultad.objects.get_or_create(
        codigo="FSI",
        defaults={"institucion": institucion, "nombre": "Facultad de Sistemas e Ingeniería"},
    )
    departamento, _ = Departamento.objects.get_or_create(
        facultad=facultad, nombre="Departamento de Computación",
    )
    campus, _ = Campus.objects.get_or_create(
        codigo="DEMO-CAMPUS",
        defaults={"institucion": institucion, "nombre": "Campus DEMO", "ciudad": "Samborondón"},
    )
    jornada, _ = Jornada.objects.get_or_create(
        nombre="Matutina DEMO",
        defaults={"hora_inicio": time(7, 0), "hora_fin": time(13, 0)},
    )
    for inicio, fin in ((time(7, 0), time(9, 0)), (time(9, 0), time(11, 0)), (time(11, 0), time(13, 0))):
        Franja.objects.get_or_create(jornada=jornada, hora_inicio=inicio, hora_fin=fin)
    teoria, _ = TipoUso.objects.get_or_create(nombre="Teoría")
    periodo, _ = PeriodoAcademico.objects.get_or_create(
        codigo=PERIODO_DEMO,
        defaults={
            "fecha_inicio": date(2027, 9, 6),
            "fecha_fin": date(2028, 1, 28),
            "fecha_limite_disponibilidad": date(2027, 8, 20),
        },
    )
    return departamento, campus, jornada, teoria, periodo


def crear_catalogo_demo():
    """Carreras, aulas y docentes de la demo. No toca registros sin la marca DEMO."""
    departamento, campus, jornada, teoria, periodo = _base()
    for codigo, nombre, curso_codigo, curso_nombre, cedula, docente_nombre, aula_codigo in CARRERAS_DEMO:
        carrera, _ = Carrera.objects.get_or_create(
            codigo=codigo,
            defaults={"facultad": departamento.facultad, "nombre": nombre},
        )
        curso, _ = Curso.objects.get_or_create(
            codigo=curso_codigo,
            defaults={"nombre": curso_nombre, "creditos": 2, "horas_teoria": 2},
        )
        curso.tipos_uso_admitidos.add(teoria)
        aula, _ = Recurso.objects.get_or_create(
            campus=campus, codigo=aula_codigo, defaults={"capacidad": 40},
        )
        aula.tipos_uso.add(teoria)
        docente, _ = Docente.objects.get_or_create(
            email=f"{codigo.lower()}@sipad-demo.edu.ec",
            defaults={
                "cedula": cedula,
                "departamento": departamento,
                "nombres": docente_nombre,
                "tipo_contrato": "Tiempo completo",
                "carga_maxima": 20,
            },
        )
        docente.campus.add(campus)
        DocenteCurso.objects.get_or_create(docente=docente, curso=curso, defaults={"prioridad": 1})
        demanda, _ = Demanda.objects.get_or_create(
            periodo=periodo, curso=curso, carrera=carrera, jornada=jornada, campus=campus,
            defaults={"num_paralelos": 1, "cupo": 30},
        )
        Paralelo.objects.get_or_create(demanda=demanda, codigo="P01", defaults={"cupo": 30})
    return periodo


def pares_demo():
    vistos = set()
    demandas = Demanda.objects.select_related("periodo", "carrera").filter(
        periodo__codigo__icontains="demo"
    )
    for demanda in demandas:
        if not es_periodo_de_demostracion(demanda.periodo):
            continue
        clave = (demanda.periodo_id, demanda.carrera_id)
        if clave in vistos:
            continue
        vistos.add(clave)
        yield demanda.periodo, demanda.carrera


@transaction.atomic
def preparar_demo_ajuste():
    """Crea el catálogo DEMO y completa un Borrador útil por cada carrera de demostración."""
    crear_catalogo_demo()
    return [
        (carrera.codigo, periodo.codigo, asegurar_borrador_demo(periodo, carrera))
        for periodo, carrera in pares_demo()
    ]
