# src/horarios/tests/test_ajuste_horario.py
from datetime import date, time
from django.test import TestCase

from horarios.models import (
    AsignacionHorario,
    Campus,
    Carrera,
    Curso,
    Demanda,
    Departamento,
    Docente,
    Facultad,
    Horario,
    Institucion,
    Jornada,
    Paralelo,
    PeriodoAcademico,
    Recurso,
)
from horarios.services import ajuste_horario_con_validacion


class AjusteHorarioConValidacionTests(TestCase):
    def setUp(self):
        # 1. Datos semilla base del Sprint
        self.inst = Institucion.objects.create(
            nombre="Universidad Espíritu Santo", ruc="0990000000001", direccion="Samborondón"
        )
        self.facultad = Facultad.objects.create(
            institucion=self.inst, codigo="FI", nombre="Facultad de Ingeniería"
        )
        self.depto = Departamento.objects.create(
            facultad=self.facultad, nombre="Ciencias de la Computación"
        )
        self.campus = Campus.objects.create(
            institucion=self.inst, nombre="Campus Principal", ciudad="Guayaquil"
        )

        # Dos carreras en el mismo período para probar cruces contra horarios Publicados
        self.carrera_comp = Carrera.objects.create(
            facultad=self.facultad, codigo="ICOM", nombre="Ingeniería en Computación", modalidad="Presencial"
        )
        self.carrera_soft = Carrera.objects.create(
            facultad=self.facultad, codigo="ISOF", nombre="Ingeniería de Software", modalidad="Presencial"
        )

        self.periodo = PeriodoAcademico.objects.create(
            codigo="2026-2",
            fecha_inicio=date(2026, 9, 1),
            fecha_fin=date(2027, 1, 31),
            fecha_limite_disp=date(2026, 8, 20),
            estado="Planificación",
        )
        self.jornada = Jornada.objects.create(
            nombre="Matutina", hora_inicio=time(7, 0), hora_fin=time(13, 0)
        )

        # Recursos (Aulas)
        self.aula_101 = Recurso.objects.create(campus=self.campus, codigo="A-101", capacidad=35)
        self.aula_102 = Recurso.objects.create(campus=self.campus, codigo="A-102", capacidad=35)

        # Docentes
        self.docente_1 = Docente.objects.create(
            departamento=self.depto,
            cedula="0911111111",
            nombres="Carlos Mendoza",
            email="cmendoza@uees.edu.ec",
            tipo_contrato="Tiempo Completo",
            carga_maxima=20,
        )
        self.docente_2 = Docente.objects.create(
            departamento=self.depto,
            cedula="0922222222",
            nombres="Ana Torres",
            email="atorres@uees.edu.ec",
            tipo_contrato="Medio Tiempo",
            carga_maxima=12,
        )

        # Cursos, Demandas y Paralelos
        self.curso_is2 = Curso.objects.create(
            codigo="ISW-301", nombre="Ingeniería de Software II", creditos=4, horas_teoria=4
        )
        self.curso_bd = Curso.objects.create(
            codigo="BDD-201", nombre="Base de Datos", creditos=4, horas_teoria=4
        )

        demanda_comp = Demanda.objects.create(
            periodo=self.periodo,
            curso=self.curso_is2,
            carrera=self.carrera_comp,
            jornada=self.jornada,
            campus=self.campus,
            num_paralelos=1,
            cupo=30,
        )
        self.paralelo_comp_a = Paralelo.objects.create(demanda=demanda_comp, codigo="A", cupo=30)

        demanda_soft = Demanda.objects.create(
            periodo=self.periodo,
            curso=self.curso_bd,
            carrera=self.carrera_soft,
            jornada=self.jornada,
            campus=self.campus,
            num_paralelos=1,
            cupo=30,
        )
        self.paralelo_soft_a = Paralelo.objects.create(demanda=demanda_soft, codigo="A", cupo=30)

        # Horario 1: Borrador (Ingeniería en Computación)
        self.horario_borrador = Horario.objects.create(
            periodo=self.periodo,
            carrera=self.carrera_comp,
            version=1,
            estado="Borrador",
        )
        self.asig_borrador_1 = AsignacionHorario.objects.create(
            horario=self.horario_borrador,
            paralelo=self.paralelo_comp_a,
            docente=self.docente_1,
            recurso=self.aula_101,
            dia_semana="Lunes",
            hora_inicio=time(8, 0),
            hora_fin=time(10, 0),
        )

        # Horario 2: Publicado (Ingeniería de Software - mismo período)
        self.horario_publicado = Horario.objects.create(
            periodo=self.periodo,
            carrera=self.carrera_soft,
            version=1,
            estado="Publicado",
        )
        self.asig_publicada = AsignacionHorario.objects.create(
            horario=self.horario_publicado,
            paralelo=self.paralelo_soft_a,
            docente=self.docente_1,  # Mismo docente ocupado el Martes 10:00-12:00 en Publicado
            recurso=self.aula_102,
            dia_semana="Martes",
            hora_inicio=time(10, 0),
            hora_fin=time(12, 0),
        )

    def test_movimiento_valido_sin_choques_guarda_en_borrador(self):
        """Mover un bloque a una franja libre y desplazada parcialmente sobre sí misma debe guardar."""
        resultado = ajuste_horario_con_validacion(
            asignacion_id=self.asig_borrador_1.id,
            nuevo_dia_semana="Lunes",
            nueva_hora_inicio=time(9, 0),  # Solapa con su posición original (8-10), debe excluirse
            nueva_hora_fin=time(11, 0),
        )

        self.assertTrue(resultado["guardado"])
        self.asig_borrador_1.refresh_from_db()
        self.assertEqual(self.asig_borrador_1.hora_inicio, time(9, 0))
        self.assertEqual(self.asig_borrador_1.hora_fin, time(11, 0))

    def test_choque_docente_contra_horario_publicado_no_guarda(self):
        """Mover el bloque al Martes 10:00-12:00 debe fallar porque docente_1 dicta en horario Publicado."""
        resultado = ajuste_horario_con_validacion(
            asignacion_id=self.asig_borrador_1.id,
            nuevo_dia_semana="Martes",
            nueva_hora_inicio=time(10, 0),
            nueva_hora_fin=time(12, 0),
        )

        self.assertFalse(resultado["guardado"])
        self.assertIn("DOCENTE", [c["tipo"] for c in resultado["conflictos"]])
        self.assertIn("PUBLICADO", [c["origen"] for c in resultado["conflictos"]])

        # Verifica que no se alteró la base de datos
        self.asig_borrador_1.refresh_from_db()
        self.assertEqual(self.asig_borrador_1.dia_semana, "Lunes")

    def test_choque_aula_contra_horario_publicado_no_guarda(self):
        """Cambiar de docente pero usar aula_102 el Martes 10:00-12:00 debe detectar choque de AULA."""
        resultado = ajuste_horario_con_validacion(
            asignacion_id=self.asig_borrador_1.id,
            nuevo_dia_semana="Martes",
            nueva_hora_inicio=time(10, 0),
            nueva_hora_fin=time(12, 0),
            nuevo_docente_id=self.docente_2.id,
            nuevo_recurso_id=self.aula_102.id,
        )

        self.assertFalse(resultado["guardado"])
        self.assertEqual(resultado["conflictos"][0]["tipo"], "AULA")

    def test_rechaza_ajuste_si_horario_no_esta_en_borrador(self):
        """No debe permitir modificar asignaciones de un horario Publicado o Aprobado."""
        resultado = ajuste_horario_con_validacion(
            asignacion_id=self.asig_publicada.id,
            nuevo_dia_semana="Viernes",
            nueva_hora_inicio=time(8, 0),
            nueva_hora_fin=time(10, 0),
        )

        self.assertFalse(resultado["guardado"])
        self.assertIn("Borrador", resultado["motivo"])