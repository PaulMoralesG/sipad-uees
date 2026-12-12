from datetime import date, time

from django.test import TestCase

from academico.models import (
    Campus, Carrera, Curso, Departamento, Docente, Facultad, Institucion, Jornada, PeriodoAcademico, Recurso,
)
from demanda.models import Demanda, Paralelo
from disponibilidad.models import DisponibilidadDocente
from horarios.models import AsignacionHorario, Horario
from .services import ajuste_horario_con_validacion


class AjusteHorarioConValidacionTests(TestCase):
    def setUp(self):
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
            fecha_limite_disponibilidad=date(2026, 8, 20),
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
            email="qa-docente-1@example.invalid",
            tipo_contrato="Tiempo Completo",
            carga_maxima=20,
        )
        self.docente_2 = Docente.objects.create(
            departamento=self.depto,
            cedula="0922222222",
            nombres="Ana Torres",
            email="qa-docente-2@example.invalid",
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
            dia_semana=1,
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
            dia_semana=2,
            hora_inicio=time(10, 0),
            hora_fin=time(12, 0),
        )

        DisponibilidadDocente.objects.bulk_create(
            DisponibilidadDocente(
                docente=self.docente_1, periodo=self.periodo, dia_semana=dia,
                hora_inicio=time(7, 0), hora_fin=time(13, 0),
            )
            for dia in (1, 2)
        )

    def test_disponibilidad_contigua_acepta_el_bloque_completo(self):
        franjas = DisponibilidadDocente.objects.filter(docente=self.docente_1, periodo=self.periodo, dia_semana=1)
        franjas.update(hora_fin=time(10, 0))
        DisponibilidadDocente.objects.create(
            docente=self.docente_1, periodo=self.periodo, dia_semana=1,
            hora_inicio=time(10, 0), hora_fin=time(11, 0),
        )
        resultado = ajuste_horario_con_validacion(
            asignacion_id=self.asig_borrador_1.id, nuevo_dia_semana=1,
            nueva_hora_inicio=time(9, 0), nueva_hora_fin=time(11, 0),
        )
        self.assertTrue(resultado["guardado"])

    def test_sin_disponibilidad_del_nuevo_docente_no_mueve_el_bloque(self):
        resultado = ajuste_horario_con_validacion(
            asignacion_id=self.asig_borrador_1.id, nuevo_dia_semana=1,
            nueva_hora_inicio=time(9, 0), nueva_hora_fin=time(11, 0),
            nuevo_docente_id=self.docente_2.id,
        )
        self.assertFalse(resultado["guardado"])
        self.assertIn("no tiene disponibilidad", resultado["motivo"])
        self.asig_borrador_1.refresh_from_db()
        self.assertEqual(self.asig_borrador_1.docente, self.docente_1)
        self.assertEqual(self.asig_borrador_1.hora_inicio, time(8, 0))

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
        self.assertEqual(self.asig_borrador_1.dia_semana, 1)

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

    def test_choque_de_paralelo_en_borrador_no_guarda(self):
        bloque = AsignacionHorario.objects.create(
            horario=self.horario_borrador,
            paralelo=self.paralelo_comp_a,
            docente=self.docente_2,
            recurso=self.aula_102,
            dia_semana=3,
            hora_inicio=time(9, 0),
            hora_fin=time(11, 0),
        )
        resultado = ajuste_horario_con_validacion(
            asignacion_id=self.asig_borrador_1.pk,
            nuevo_dia_semana=3,
            nueva_hora_inicio=time(9, 0),
            nueva_hora_fin=time(11, 0),
        )
        self.assertFalse(resultado["guardado"])
        self.assertEqual(
            [(c["tipo"], c["origen"], c["asignacion_conflictiva_id"]) for c in resultado["conflictos"]],
            [("PARALELO", "BORRADOR", bloque.pk)],
        )
        self.asig_borrador_1.refresh_from_db()
        self.assertEqual(self.asig_borrador_1.dia_semana, 1)

    def test_publicado_sigue_vigente_con_una_version_aprobada_posterior(self):
        Horario.objects.create(
            periodo=self.periodo, carrera=self.carrera_soft, version=2, estado="Aprobado",
        )
        resultado = ajuste_horario_con_validacion(
            asignacion_id=self.asig_borrador_1.pk, nuevo_dia_semana=2,
            nueva_hora_inicio=time(10, 0), nueva_hora_fin=time(12, 0),
        )
        self.assertFalse(resultado["guardado"])
        self.assertEqual([c["origen"] for c in resultado["conflictos"]], ["PUBLICADO"])

    def test_versiones_reemplazadas_dejan_de_generar_choques(self):
        self.horario_publicado.estado = "Aprobado"
        self.horario_publicado.save(update_fields=["estado"])
        version_anterior = Horario.objects.create(
            periodo=self.periodo, carrera=self.carrera_soft, version=2, estado="Publicado",
        )
        AsignacionHorario.objects.create(
            horario=version_anterior, paralelo=self.paralelo_soft_a,
            docente=self.docente_1, recurso=self.aula_102, dia_semana=2,
            hora_inicio=time(10, 0), hora_fin=time(12, 0),
        )
        Horario.objects.create(
            periodo=self.periodo, carrera=self.carrera_soft, version=3, estado="Publicado",
        )
        resultado = ajuste_horario_con_validacion(
            asignacion_id=self.asig_borrador_1.pk, nuevo_dia_semana=2,
            nueva_hora_inicio=time(10, 0), nueva_hora_fin=time(12, 0),
        )
        self.assertTrue(resultado["guardado"])
        self.asig_borrador_1.refresh_from_db()
        self.assertEqual(self.asig_borrador_1.dia_semana, 2)

    def test_detecta_choque_con_version_aprobada(self):
        self.horario_publicado.estado = "Aprobado"
        self.horario_publicado.save(update_fields=["estado"])
        resultado = ajuste_horario_con_validacion(
            asignacion_id=self.asig_borrador_1.pk, nuevo_dia_semana=2,
            nueva_hora_inicio=time(10, 0), nueva_hora_fin=time(12, 0),
        )
        self.assertFalse(resultado["guardado"])
        self.assertEqual([c["origen"] for c in resultado["conflictos"]], ["APROBADO"])

    def test_franjas_contiguas_sin_choque(self):
        resultado = ajuste_horario_con_validacion(
            asignacion_id=self.asig_borrador_1.pk, nuevo_dia_semana=2,
            nueva_hora_inicio=time(8, 0), nueva_hora_fin=time(10, 0),
        )
        self.assertTrue(resultado["guardado"])

    def test_rechaza_dia_hora_o_recurso_invalidos(self):
        casos = (
            {"nuevo_dia_semana": 8},
            {"nueva_hora_inicio": time(12, 0)},
            {"nuevo_recurso_id": 0},
        )
        for cambios in casos:
            with self.subTest(cambios=cambios):
                datos = dict(
                    asignacion_id=self.asig_borrador_1.pk, nuevo_dia_semana=2,
                    nueva_hora_inicio=time(8, 0), nueva_hora_fin=time(10, 0),
                )
                resultado = ajuste_horario_con_validacion(**(datos | cambios))
                self.assertFalse(resultado["guardado"])
        self.asig_borrador_1.refresh_from_db()
        self.assertEqual(self.asig_borrador_1.dia_semana, 1)
        self.assertEqual(self.asig_borrador_1.recurso_id, self.aula_101.pk)

    def test_rechaza_paralelo_de_otra_carrera(self):
        resultado = ajuste_horario_con_validacion(
            asignacion_id=self.asig_borrador_1.pk, nuevo_dia_semana=2,
            nueva_hora_inicio=time(8, 0), nueva_hora_fin=time(10, 0),
            nuevo_paralelo_id=self.paralelo_soft_a.pk,
        )
        self.assertFalse(resultado["guardado"])
        self.assertIn("la carrera", resultado["motivo"])
        self.asig_borrador_1.refresh_from_db()
        self.assertEqual(self.asig_borrador_1.paralelo_id, self.paralelo_comp_a.pk)
