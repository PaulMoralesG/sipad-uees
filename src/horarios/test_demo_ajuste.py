"""Datos de demostración del ajuste, separados de los datos reales (SIPAD-149)."""
from datetime import date, time

from django.core.management import call_command
from django.test import TestCase

from academico.models import (
    Campus,
    Carrera,
    Curso,
    Departamento,
    Docente,
    DocenteCurso,
    Facultad,
    Institucion,
    Jornada,
    PeriodoAcademico,
    Recurso,
    TipoUso,
)
from demanda.models import Demanda, Paralelo
from disponibilidad.models import DisponibilidadDocente

from .demo_ajuste import PERIODO_DEMO, borrador_con_bloques_sin_choques
from .models import Horario


class DemoAjusteSIPAD149Tests(TestCase):
    def test_cada_carrera_demo_queda_con_bloques_y_no_toca_los_datos_reales(self):
        institucion = Institucion.objects.create(nombre="Otra universidad", ruc="0990000000149")
        facultad = Facultad.objects.create(institucion=institucion, codigo="REAL", nombre="Real")
        departamento = Departamento.objects.create(facultad=facultad, nombre="Real")
        campus = Campus.objects.create(institucion=institucion, nombre="Campus real", codigo="REAL-CAMPUS")
        jornada = Jornada.objects.create(nombre="Nocturna real", hora_inicio=time(18, 0), hora_fin=time(22, 0))
        periodo = PeriodoAcademico.objects.create(
            codigo="2027-REAL", fecha_inicio=date(2027, 4, 5), fecha_fin=date(2027, 8, 20),
        )
        carrera = Carrera.objects.create(facultad=facultad, codigo="REAL-ISW", nombre="Estudios de Demografía")
        curso = Curso.objects.create(codigo="REAL101", nombre="Curso real", creditos=2, horas_teoria=2)
        teoria, _ = TipoUso.objects.get_or_create(nombre="Teoría")
        aula = Recurso.objects.create(campus=campus, codigo="R-101", capacidad=40)
        aula.tipos_uso.add(teoria)
        docente = Docente.objects.create(
            departamento=departamento, cedula="0910000148", nombres="Docente real",
            email="real@uees.edu.ec", tipo_contrato="Tiempo completo", carga_maxima=20,
        )
        docente.campus.add(campus)
        DocenteCurso.objects.create(docente=docente, curso=curso)
        demanda = Demanda.objects.create(
            periodo=periodo, curso=curso, carrera=carrera, jornada=jornada, campus=campus,
            num_paralelos=1, cupo=30,
        )
        Paralelo.objects.create(demanda=demanda, codigo="P01", cupo=30)
        DisponibilidadDocente.objects.create(
            docente=docente, periodo=periodo, dia_semana=1, hora_inicio=time(18, 0), hora_fin=time(22, 0),
        )
        real = Horario.objects.create(periodo=periodo, carrera=carrera, version=1, estado="Borrador")

        call_command("preparar_demo_ajuste")

        real.refresh_from_db()
        self.assertFalse(real.asignaciones.exists())
        self.assertEqual(Horario.objects.filter(carrera=carrera).count(), 1)
        self.assertEqual(DisponibilidadDocente.objects.filter(docente=docente, periodo=periodo).count(), 1)
        for codigo in ("DEMO-TI", "DEMO-ISW", "DEMO-ICD"):
            demo = Carrera.objects.get(codigo=codigo)
            periodo_demo = PeriodoAcademico.objects.get(codigo=PERIODO_DEMO)
            horario = borrador_con_bloques_sin_choques(periodo_demo, demo)
            self.assertIsNotNone(horario)
            self.assertGreater(horario.asignaciones.count(), 0)
            self.assertEqual(horario.estado, "Borrador")

        antes = Horario.objects.count()
        call_command("preparar_demo_ajuste")
        self.assertEqual(Horario.objects.count(), antes)

    def test_completa_la_disponibilidad_de_una_carrera_demo_que_estaba_vacia(self):
        institucion = Institucion.objects.create(nombre="UEES demo", ruc="0990000000150")
        facultad = Facultad.objects.create(institucion=institucion, codigo="FDEMO", nombre="Demo")
        departamento = Departamento.objects.create(facultad=facultad, nombre="Demo")
        campus = Campus.objects.create(institucion=institucion, nombre="Campus suelto", codigo="DEMO-SUELTO")
        jornada = Jornada.objects.create(nombre="Matutina suelta", hora_inicio=time(7, 0), hora_fin=time(13, 0))
        periodo = PeriodoAcademico.objects.create(
            codigo="2026-DEMO", fecha_inicio=date(2026, 5, 4), fecha_fin=date(2026, 8, 28),
        )
        carrera = Carrera.objects.create(facultad=facultad, codigo="DEMO-SUELTA", nombre="Carrera suelta DEMO")
        curso = Curso.objects.create(codigo="DEMO-SUELTA101", nombre="Curso suelto", creditos=2, horas_teoria=2)
        teoria, _ = TipoUso.objects.get_or_create(nombre="Teoría")
        curso.tipos_uso_admitidos.add(teoria)
        aula = Recurso.objects.create(campus=campus, codigo="DEMO-A-SUELTA", capacidad=40)
        aula.tipos_uso.add(teoria)
        docente = Docente.objects.create(
            departamento=departamento, cedula="0910000147", nombres="Docente suelto",
            email="suelto@sipad-demo.edu.ec", tipo_contrato="Tiempo completo", carga_maxima=20,
        )
        docente.campus.add(campus)
        DocenteCurso.objects.create(docente=docente, curso=curso)
        demanda = Demanda.objects.create(
            periodo=periodo, curso=curso, carrera=carrera, jornada=jornada, campus=campus,
            num_paralelos=1, cupo=30,
        )
        Paralelo.objects.create(demanda=demanda, codigo="P01", cupo=30)
        DisponibilidadDocente.objects.create(
            docente=docente, periodo=periodo, dia_semana=1, hora_inicio=time(18, 0), hora_fin=time(22, 0),
        )
        DisponibilidadDocente.objects.create(
            docente=docente, periodo=periodo, dia_semana=2, hora_inicio=time(7, 0), hora_fin=time(8, 0),
        )
        Horario.objects.create(periodo=periodo, carrera=carrera, version=1, estado="Borrador")

        call_command("preparar_demo_ajuste")

        horario = borrador_con_bloques_sin_choques(periodo, carrera)
        self.assertIsNotNone(horario)
        self.assertGreater(horario.version, 1)
        self.assertTrue(
            DisponibilidadDocente.objects.filter(
                docente=docente, periodo=periodo, hora_inicio=time(7, 0), hora_fin=time(13, 0),
            ).exists()
        )
        fuera = DisponibilidadDocente.objects.filter(
            docente=docente, periodo=periodo, hora_inicio=time(18, 0),
        )
        self.assertTrue(fuera.exists())

        martes = DisponibilidadDocente.objects.filter(docente=docente, periodo=periodo, dia_semana=2)
        self.assertEqual(
            list(martes.order_by("hora_inicio").values_list("hora_inicio", "hora_fin")),
            [(time(7, 0), time(8, 0)), (time(8, 0), time(13, 0))],
        )
