import datetime as dt

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from academico import models as academico
from demanda.models import Demanda, Paralelo
from disponibilidad.models import DisponibilidadDocente


PERIODO_QA = "QA-2027-1"
CURSOS = [
    ("01", "Programación I", 2, 0),
    ("02", "Bases de datos", 2, 2),
    ("03", "Redes de computadores", 1, 1),
    ("04", "Ingeniería de software", 2, 0),
    ("05", "Sistemas operativos", 2, 0),
    ("06", "Estadística aplicada", 2, 0),
    ("07", "Programación para datos", 1, 2),
    ("08", "Visualización de datos", 2, 0),
    ("09", "Aprendizaje automático", 2, 2),
    ("10", "Ética de datos", 2, 0),
]
CURSOS_POR_CARRERA = {
    "SW": ("01", "02", "03", "04", "05"),
    "CD": ("01", "06", "07", "08", "09", "10"),
}
DOCENTES = [
    ("01", ("01", "05"), ((1, 7, 13), (3, 7, 10))),
    ("02", ("02",), ((2, 7, 12), (4, 7, 12))),
    ("03", ("03",), ((2, 7, 10), (5, 7, 10))),
    ("04", ("04", "05"), ((3, 7, 10), (5, 9, 12))),
    ("05", ("06", "10"), ((1, 13, 18), (3, 13, 16))),
    ("06", ("07",), ((2, 13, 17), (4, 13, 17))),
    ("07", ("08", "06"), ((3, 13, 16), (5, 13, 17))),
    ("08", ("09",), ((4, 13, 18), (5, 13, 18))),
]
RECURSOS = {
    "Teoría": (("A25", 25), ("A30", 30), ("A35", 35), ("A40", 40), ("A45", 45)),
    "Laboratorio de cómputo": (("L20", 20), ("L25", 25), ("L30", 30)),
}
DEMANDA = [
    ("SW", "01", "AM", ("P01",), 24),
    ("CD", "01", "AM", ("P02",), 28),
    ("SW", "02", "AM", ("P01", "P02"), 26),
    ("SW", "03", "AM", ("P01",), 22),
    ("SW", "04", "AM", ("P01",), 44),
    ("SW", "05", "AM", ("P01",), 34),
    ("CD", "06", "PM", ("P01",), 34),
    ("CD", "07", "PM", ("P01",), 20),
    ("CD", "08", "PM", ("P01",), 29),
    ("CD", "09", "PM", ("P01",), 25),
    ("CD", "10", "PM", ("P01",), 46),
]


class Command(BaseCommand):
    help = "Carga los datos sintéticos de SIPAD-92 para probar el motor de horarios."

    @transaction.atomic
    def handle(self, *args, **options):
        periodo, _ = academico.PeriodoAcademico.objects.select_for_update().get_or_create(
            codigo=PERIODO_QA,
            defaults={
                "fecha_inicio": dt.date(2027, 4, 5),
                "fecha_fin": dt.date(2027, 8, 20),
                "fecha_limite_disponibilidad": dt.date(2027, 3, 15),
            },
        )
        institucion, _ = academico.Institucion.objects.get_or_create(
            nombre="Institución ficticia QA SIPAD-92",
        )
        facultad, _ = academico.Facultad.objects.get_or_create(
            codigo="QA92-FAC",
            defaults={"institucion": institucion, "nombre": "Facultad de Tecnología QA"},
        )
        departamento, _ = academico.Departamento.objects.get_or_create(
            facultad=facultad, nombre="Departamento de Computación QA",
        )
        campus, _ = academico.Campus.objects.get_or_create(
            institucion=institucion, nombre="Campus QA SIPAD-92",
        )
        jornadas = self.cargar_jornadas()
        cursos = self.cargar_cursos()
        carreras = self.cargar_carreras(facultad, cursos)
        self.cargar_docentes(departamento, campus, cursos, periodo)
        self.cargar_recursos(campus)
        self.cargar_demanda(periodo, campus, carreras, cursos, jornadas)

        total_paralelos = sum(len(codigos) for _, _, _, codigos, _ in DEMANDA)
        self.stdout.write(self.style.SUCCESS(
            f"{periodo.codigo}: {len(cursos)} cursos, {len(DOCENTES)} docentes, "
            f"{sum(map(len, RECURSOS.values()))} recursos y {total_paralelos} paralelos."
        ))

    @staticmethod
    def cargar_jornadas():
        jornadas = {}
        for clave, nombre, inicio, fin in (
            ("AM", "Matutina", 7, 13),
            ("PM", "Vespertina", 13, 18),
        ):
            jornadas[clave], _ = academico.Jornada.objects.get_or_create(
                nombre=f"QA92 {nombre}",
                defaults={"hora_inicio": dt.time(inicio), "hora_fin": dt.time(fin)},
            )
        return jornadas

    @staticmethod
    def cargar_cursos():
        cursos = {}
        for numero, nombre, teoria, laboratorio in CURSOS:
            cursos[numero], _ = academico.Curso.objects.get_or_create(
                codigo=f"QA92-C{numero}",
                defaults={
                    "nombre": nombre,
                    "creditos": teoria + laboratorio,
                    "horas_teoria": teoria,
                    "horas_laboratorio": laboratorio,
                },
            )
        return cursos

    @staticmethod
    def cargar_carreras(facultad, cursos):
        carreras = {}
        for clave, nombre in (("SW", "Ingeniería de Software QA"), ("CD", "Ciencia de Datos QA")):
            carrera, _ = academico.Carrera.objects.get_or_create(
                codigo=f"QA92-{clave}", defaults={"facultad": facultad, "nombre": nombre},
            )
            plan, _ = academico.PlanEstudio.objects.get_or_create(
                codigo=f"QA92-{clave}-PLAN",
                defaults={"carrera": carrera, "nombre": f"Plan QA {nombre}", "anio_vigencia": 2027},
            )
            for numero in CURSOS_POR_CARRERA[clave]:
                academico.PlanEstudioCurso.objects.get_or_create(
                    plan_estudio=plan, curso=cursos[numero], defaults={"nivel": 1},
                )
            carreras[clave] = carrera
        return carreras

    @staticmethod
    def cargar_docentes(departamento, campus, cursos, periodo):
        for numero, cursos_habilitados, disponibilidad in DOCENTES:
            email = f"qa92-docente-{numero}@example.invalid"
            docente, _ = academico.Docente.objects.get_or_create(
                cedula=f"00000920{numero}",
                defaults={
                    "departamento": departamento,
                    "nombres": f"Docente QA {numero}",
                    "email": email,
                    "tipo_contrato": "Tiempo completo",
                    "carga_maxima": 12,
                },
            )
            if docente.email != email or docente.departamento_id != departamento.pk:
                raise CommandError(f"La cédula sintética del docente QA {numero} ya está en uso.")
            docente.campus.add(campus)
            for numero_curso in cursos_habilitados:
                academico.DocenteCurso.objects.get_or_create(
                    docente=docente, curso=cursos[numero_curso],
                )
            for dia, inicio, fin in disponibilidad:
                DisponibilidadDocente.objects.get_or_create(
                    docente=docente,
                    periodo=periodo,
                    dia_semana=dia,
                    hora_inicio=dt.time(inicio),
                    hora_fin=dt.time(fin),
                )

    @staticmethod
    def cargar_recursos(campus):
        for nombre_tipo, recursos in RECURSOS.items():
            tipo, _ = academico.TipoUso.objects.get_or_create(nombre=nombre_tipo)
            for clave, capacidad in recursos:
                recurso, _ = academico.Recurso.objects.get_or_create(
                    campus=campus, codigo=f"QA92-{clave}", defaults={"capacidad": capacidad},
                )
                recurso.tipos_uso.add(tipo)

    @staticmethod
    def cargar_demanda(periodo, campus, carreras, cursos, jornadas):
        for clave_carrera, numero_curso, turno, paralelos, cupo in DEMANDA:
            demanda, _ = Demanda.objects.get_or_create(
                periodo=periodo,
                carrera=carreras[clave_carrera],
                curso=cursos[numero_curso],
                jornada=jornadas[turno],
                campus=campus,
                defaults={"num_paralelos": len(paralelos), "cupo": cupo},
            )
            for codigo in paralelos:
                Paralelo.objects.get_or_create(
                    demanda=demanda, codigo=codigo, defaults={"cupo": cupo},
                )
