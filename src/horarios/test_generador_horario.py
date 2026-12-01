"""Pruebas automatizadas del motor de generación de horarios (HU10 / SIPAD-32)."""
from datetime import date, time

from django.contrib.auth.models import Group, User
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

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
from horarios.models import AsignacionHorario, Horario, ReglaAsignacion
from horarios.motor.generador import generar_propuesta_horario
from horarios.services import generar_propuesta_horario_servicio


class GeneradorHorarioUnitTests(TestCase):
    """Pruebas unitarias e integración para HU10 (SIPAD-32, SIPAD-53, SIPAD-54)."""

    def setUp(self):
        self.inst = Institucion.objects.create(nombre="UEES", ruc="0991313125001")
        self.fac = Facultad.objects.create(institucion=self.inst, codigo="FSI", nombre="Sistemas")
        self.dep = Departamento.objects.create(facultad=self.fac, nombre="Computación")
        self.campus = Campus.objects.create(institucion=self.inst, nombre="Samborondón")

        self.carrera_sw = Carrera.objects.create(facultad=self.fac, codigo="ISW", nombre="Software")
        self.carrera_cd = Carrera.objects.create(facultad=self.fac, codigo="ICD", nombre="Ciencia de Datos")

        self.periodo = PeriodoAcademico.objects.create(
            codigo="2027-1",
            fecha_inicio=date(2027, 4, 5),
            fecha_fin=date(2027, 8, 20),
            fecha_limite_disponibilidad=date(2027, 3, 15),
        )
        self.jornada = Jornada.objects.create(
            nombre="Matutina", hora_inicio=time(7, 0), hora_fin=time(13, 0)
        )

        self.tipo_teoria, _ = TipoUso.objects.get_or_create(nombre="Teoría")
        self.tipo_lab, _ = TipoUso.objects.get_or_create(nombre="Laboratorio de cómputo")

        self.aula_teoria = Recurso.objects.create(campus=self.campus, codigo="A-101", capacidad=35)
        self.aula_teoria.tipos_uso.add(self.tipo_teoria)

        self.aula_lab = Recurso.objects.create(campus=self.campus, codigo="LAB-1", capacidad=25)
        self.aula_lab.tipos_uso.add(self.tipo_lab)

        self.docente_1 = Docente.objects.create(
            departamento=self.dep,
            cedula="0910000001",
            nombres="María Torres",
            email="mtorres@uees.edu.ec",
            tipo_contrato="Tiempo completo",
            carga_maxima=16,
        )
        self.docente_1.campus.add(self.campus)

        self.curso_prog = Curso.objects.create(
            codigo="ISW101",
            nombre="Programación I",
            creditos=4,
            horas_teoria=2,
            horas_laboratorio=2,
        )
        DocenteCurso.objects.create(docente=self.docente_1, curso=self.curso_prog, prioridad=1)

        DisponibilidadDocente.objects.create(
            docente=self.docente_1,
            periodo=self.periodo,
            dia_semana=1,
            hora_inicio=time(7, 0),
            hora_fin=time(12, 0),
        )
        DisponibilidadDocente.objects.create(
            docente=self.docente_1,
            periodo=self.periodo,
            dia_semana=3,
            hora_inicio=time(7, 0),
            hora_fin=time(12, 0),
        )

    def test_genera_siempre_en_borrador_con_version_incremental(self):
        """Verifica criterio PO (SIPAD-53): estado Borrador y versionamiento incremental."""
        demanda = Demanda.objects.create(
            periodo=self.periodo,
            curso=self.curso_prog,
            carrera=self.carrera_sw,
            jornada=self.jornada,
            campus=self.campus,
            num_paralelos=1,
            cupo=25,
        )
        Paralelo.objects.create(demanda=demanda, codigo="P01", cupo=25)

        res_v1 = generar_propuesta_horario(periodo=self.periodo, carrera=self.carrera_sw)
        self.assertEqual(res_v1.horario.estado, "Borrador")
        self.assertEqual(res_v1.horario.version, 1)
        self.assertEqual(res_v1.paralelos_asignados, 1)
        self.assertEqual(res_v1.porcentaje_asignacion, 100.0)
        self.assertEqual(res_v1.no_asignados, [])

        # Al volver a generar en el mismo período y carrera, crea v2 también en Borrador
        res_v2 = generar_propuesta_horario(periodo=self.periodo, carrera=self.carrera_sw)
        self.assertEqual(res_v2.horario.estado, "Borrador")
        self.assertEqual(res_v2.horario.version, 2)

    def test_respeta_disponibilidad_capacidad_y_tipo_aula(self):
        """Verifica criterio 1: bloques de teoría van a aula de Teoría y lab a Laboratorio."""
        demanda = Demanda.objects.create(
            periodo=self.periodo,
            curso=self.curso_prog,
            carrera=self.carrera_sw,
            jornada=self.jornada,
            campus=self.campus,
            num_paralelos=1,
            cupo=25,
        )
        Paralelo.objects.create(demanda=demanda, codigo="P01", cupo=25)

        resultado = generar_propuesta_horario(periodo=self.periodo, carrera=self.carrera_sw)
        asignaciones = list(resultado.horario.asignaciones.select_related("recurso", "docente"))
        self.assertEqual(len(asignaciones), 2)

        for asig in asignaciones:
            self.assertEqual(asig.docente_id, self.docente_1.id)
            self.assertIn(asig.dia_semana, (1, 3))
            self.assertGreaterEqual(asig.hora_inicio, time(7, 0))
            self.assertLessEqual(asig.hora_fin, time(12, 0))
            self.assertGreaterEqual(asig.recurso.capacidad, 25)

        recursos_usados = {a.recurso.codigo for a in asignaciones}
        self.assertEqual(recursos_usados, {"A-101", "LAB-1"})

    def test_reporta_porcentaje_y_causa_de_no_asignados(self):
        """Verifica criterio 2: porcentaje exacto y causa detallada para paralelos no asignados."""
        # Paralelo 1: viable (cupo 25 <= LAB-1 25)
        dem_ok = Demanda.objects.create(
            periodo=self.periodo,
            curso=self.curso_prog,
            carrera=self.carrera_sw,
            jornada=self.jornada,
            campus=self.campus,
            num_paralelos=1,
            cupo=25,
        )
        Paralelo.objects.create(demanda=dem_ok, codigo="P01", cupo=25)

        # Paralelo 2: curso sin docente habilitado
        curso_sin_doc = Curso.objects.create(
            codigo="ISW999", nombre="Tesis", creditos=2, horas_teoria=2
        )
        dem_sin_doc = Demanda.objects.create(
            periodo=self.periodo,
            curso=curso_sin_doc,
            carrera=self.carrera_sw,
            jornada=self.jornada,
            campus=self.campus,
            num_paralelos=1,
            cupo=20,
        )
        Paralelo.objects.create(demanda=dem_sin_doc, codigo="P01", cupo=20)

        # Paralelo 3: laboratorio con cupo 30 (LAB-1 solo tiene capacidad 25)
        curso_lab_grande = Curso.objects.create(
            codigo="ISW888", nombre="Redes Avanzadas", creditos=2, horas_laboratorio=2
        )
        DocenteCurso.objects.create(docente=self.docente_1, curso=curso_lab_grande)
        dem_cap = Demanda.objects.create(
            periodo=self.periodo,
            curso=curso_lab_grande,
            carrera=self.carrera_sw,
            jornada=self.jornada,
            campus=self.campus,
            num_paralelos=1,
            cupo=30,
        )
        Paralelo.objects.create(demanda=dem_cap, codigo="P01", cupo=30)

        resultado = generar_propuesta_horario(periodo=self.periodo, carrera=self.carrera_sw)
        self.assertEqual(resultado.total_paralelos, 3)
        self.assertEqual(resultado.paralelos_asignados, 1)
        self.assertEqual(resultado.porcentaje_asignacion, 33.33)
        self.assertEqual(len(resultado.no_asignados), 2)

        causas = {item.curso_codigo: item.causa for item in resultado.no_asignados}
        self.assertIn("docentes habilitados", causas["ISW999"].lower())
        self.assertIn("capacidad insuficiente", causas["ISW888"].lower())

    def test_respeta_tipos_admitidos_y_conserva_la_causa_en_el_borrador(self):
        self.curso_prog.horas_laboratorio = 0
        self.curso_prog.save(update_fields=["horas_laboratorio"])
        self.curso_prog.tipos_uso_admitidos.add(self.tipo_lab)
        self.aula_lab.capacidad = 10
        self.aula_lab.save(update_fields=["capacidad"])
        demanda = Demanda.objects.create(
            periodo=self.periodo, carrera=self.carrera_sw, curso=self.curso_prog,
            jornada=self.jornada, campus=self.campus, num_paralelos=1, cupo=25,
        )
        Paralelo.objects.create(demanda=demanda, codigo="P01", cupo=25)

        resultado = generar_propuesta_horario(periodo=self.periodo, carrera=self.carrera_sw)
        self.assertEqual(resultado.paralelos_asignados, 0)
        self.assertIn("Capacidad insuficiente", resultado.no_asignados[0].causa)
        self.assertFalse(resultado.horario.asignaciones.exists())

        self.curso_prog.tipos_uso_admitidos.add(self.tipo_teoria)
        nueva_version = generar_propuesta_horario(periodo=self.periodo, carrera=self.carrera_sw)
        self.assertEqual(nueva_version.paralelos_asignados, 1)
        self.assertEqual(nueva_version.horario.asignaciones.get().recurso, self.aula_teoria)

        usuario = User.objects.create_user("coord.resultados")
        usuario.groups.add(Group.objects.get(name="Coordinador académico"))
        self.client.force_login(usuario)
        respuesta = self.client.get(reverse("horarios:index"), {"horario_id": resultado.horario.pk})
        self.assertContains(respuesta, 'aria-label="Tabla de paralelos no asignados"')
        self.assertContains(respuesta, resultado.no_asignados[0].causa)
        self.assertContains(respuesta, "0.00%")

    def test_utiliza_un_tipo_admitido_alternativo_si_el_preferido_no_alcanza(self):
        self.curso_prog.horas_laboratorio = 0
        self.curso_prog.save(update_fields=["horas_laboratorio"])
        self.curso_prog.tipos_uso_admitidos.add(self.tipo_teoria, self.tipo_lab)
        self.aula_teoria.capacidad = 10
        self.aula_teoria.save(update_fields=["capacidad"])
        demanda = Demanda.objects.create(
            periodo=self.periodo, carrera=self.carrera_sw, curso=self.curso_prog,
            jornada=self.jornada, campus=self.campus, num_paralelos=1, cupo=25,
        )
        Paralelo.objects.create(demanda=demanda, codigo="P01", cupo=25)

        resultado = generar_propuesta_horario(periodo=self.periodo, carrera=self.carrera_sw)
        self.assertEqual(resultado.horario.asignaciones.get().recurso, self.aula_lab)

    def test_consultar_un_horario_anterior_conserva_su_observacion(self):
        horario = Horario.objects.create(
            periodo=self.periodo, carrera=self.carrera_sw, observacion="Resumen previo de la propuesta."
        )
        usuario = User.objects.create_user("coord.historial")
        usuario.groups.add(Group.objects.get(name="Coordinador académico"))
        self.client.force_login(usuario)
        respuesta = self.client.get(reverse("horarios:index"), {"horario_id": horario.pk})
        self.assertContains(respuesta, horario.observacion)
        self.assertNotContains(respuesta, 'role="progressbar"')

    def test_consistencia_choques_contra_aprobados_y_publicados_sipad_54(self):
        """Verifica criterio PO (SIPAD-54): evita choques de docente y aula contra horarios vigentes."""
        # Carrera Ciencia de Datos tiene horario Publicado ocupando a docente_1 el Lunes 07:00-12:00
        dem_cd = Demanda.objects.create(
            periodo=self.periodo,
            curso=self.curso_prog,
            carrera=self.carrera_cd,
            jornada=self.jornada,
            campus=self.campus,
            num_paralelos=1,
            cupo=20,
        )
        par_cd = Paralelo.objects.create(demanda=dem_cd, codigo="P01", cupo=20)
        horario_pub = Horario.objects.create(
            periodo=self.periodo, carrera=self.carrera_cd, version=1, estado="Publicado"
        )
        AsignacionHorario.objects.create(
            horario=horario_pub,
            paralelo=par_cd,
            docente=self.docente_1,
            recurso=self.aula_teoria,
            dia_semana=1,
            hora_inicio=time(7, 0),
            hora_fin=time(12, 0),
        )

        # Ahora generamos horario para Software en el mismo período:
        # El motor NO debe asignar nada el Lunes 07:00-12:00 para docente_1; debe usar Miércoles (día 3).
        dem_sw = Demanda.objects.create(
            periodo=self.periodo,
            curso=self.curso_prog,
            carrera=self.carrera_sw,
            jornada=self.jornada,
            campus=self.campus,
            num_paralelos=1,
            cupo=20,
        )
        Paralelo.objects.create(demanda=dem_sw, codigo="P01", cupo=20)

        resultado = generar_propuesta_horario(periodo=self.periodo, carrera=self.carrera_sw)
        self.assertEqual(resultado.paralelos_asignados, 1)
        for asig in resultado.horario.asignaciones.all():
            self.assertEqual(asig.dia_semana, 3)

    def test_ubica_clase_en_franja_libre_despues_de_ocupacion(self):
        DisponibilidadDocente.objects.filter(docente=self.docente_1, dia_semana=3).delete()
        DisponibilidadDocente.objects.filter(docente=self.docente_1, dia_semana=1).update(
            hora_fin=time(8, 35)
        )
        ReglaAsignacion.objects.create(
            codigo="DURACION_HORA_ACADEMICA", nombre="Hora de 45 minutos",
            tipo="RESTRICCION", carrera=self.carrera_sw, tipo_valor="ENTERO", valor="45",
        )
        self.curso_prog.horas_teoria = 1
        self.curso_prog.horas_laboratorio = 0
        self.curso_prog.save(update_fields=["horas_teoria", "horas_laboratorio"])

        docente_ocupacion = Docente.objects.create(
            departamento=self.dep, cedula="0910000010", nombres="Docente QA",
            email="ocupacion.qa@example.test", tipo_contrato="Tiempo completo", carga_maxima=16,
        )
        demanda_vigente = Demanda.objects.create(
            periodo=self.periodo, curso=self.curso_prog, carrera=self.carrera_cd,
            jornada=self.jornada, campus=self.campus, num_paralelos=1, cupo=20,
        )
        paralelo_vigente = Paralelo.objects.create(demanda=demanda_vigente, codigo="P01", cupo=20)
        horario_vigente = Horario.objects.create(
            periodo=self.periodo, carrera=self.carrera_cd, version=1, estado="Aprobado",
        )
        AsignacionHorario.objects.create(
            horario=horario_vigente, paralelo=paralelo_vigente, docente=docente_ocupacion,
            recurso=self.aula_teoria, dia_semana=1, hora_inicio=time(7), hora_fin=time(7, 50),
        )
        demanda = Demanda.objects.create(
            periodo=self.periodo, curso=self.curso_prog, carrera=self.carrera_sw,
            jornada=self.jornada, campus=self.campus, num_paralelos=1, cupo=20,
        )
        Paralelo.objects.create(demanda=demanda, codigo="P01", cupo=20)

        resultado = generar_propuesta_horario(periodo=self.periodo, carrera=self.carrera_sw)

        self.assertEqual(resultado.paralelos_asignados, 1, resultado.no_asignados)
        bloque = resultado.horario.asignaciones.get()
        self.assertEqual(bloque.recurso, self.aula_teoria)
        self.assertEqual((bloque.hora_inicio, bloque.hora_fin), (time(7, 50), time(8, 35)))

    def test_ubica_segunda_clase_al_terminar_pausa_minima_configurada(self):
        DisponibilidadDocente.objects.filter(docente=self.docente_1, dia_semana=3).delete()
        DisponibilidadDocente.objects.filter(docente=self.docente_1, dia_semana=1).update(
            hora_fin=time(8, 42)
        )
        for codigo, valor in (
            ("DURACION_HORA_ACADEMICA", "45"),
            ("MAX_HORAS_CONTINUAS", "1"),
            ("PAUSA_MINIMA", "12"),
        ):
            ReglaAsignacion.objects.create(
                codigo=codigo, nombre=codigo, tipo="RESTRICCION",
                carrera=self.carrera_sw, tipo_valor="ENTERO", valor=valor,
            )
        self.curso_prog.horas_teoria = 1
        self.curso_prog.horas_laboratorio = 0
        self.curso_prog.save(update_fields=["horas_teoria", "horas_laboratorio"])
        demanda = Demanda.objects.create(
            periodo=self.periodo, curso=self.curso_prog, carrera=self.carrera_sw,
            jornada=self.jornada, campus=self.campus, num_paralelos=2, cupo=20,
        )
        Paralelo.objects.create(demanda=demanda, codigo="P01", cupo=20)
        Paralelo.objects.create(demanda=demanda, codigo="P02", cupo=20)

        resultado = generar_propuesta_horario(periodo=self.periodo, carrera=self.carrera_sw)

        self.assertEqual(resultado.paralelos_asignados, 2, resultado.no_asignados)
        bloques = list(resultado.horario.asignaciones.order_by("hora_inicio").values_list(
            "hora_inicio", "hora_fin",
        ))
        self.assertEqual(bloques, [(time(7), time(7, 45)), (time(7, 57), time(8, 42))])

    def test_ejecucion_con_datos_semilla_sprint_sipad_92(self):
        """Ejecuta el comando cargar_datos_qa_sipad y valida la generación sobre los datos semilla."""
        from .motor.choques import detectar_choques_horario

        call_command("cargar_datos_qa_sipad")

        periodo_qa = PeriodoAcademico.objects.get(codigo="QA-2027-1")
        carrera_sw = Carrera.objects.get(codigo="QA92-SW")
        carrera_cd = Carrera.objects.get(codigo="QA92-CD")

        res_sw = generar_propuesta_horario_servicio(
            periodo_id=periodo_qa.id, carrera_id=carrera_sw.id
        )
        self.assertTrue(res_sw["generado"])
        self.assertEqual(res_sw["estado"], "Borrador")
        self.assertEqual(res_sw["total_paralelos"], 6)
        self.assertEqual(res_sw["paralelos_asignados"], 6)
        self.assertEqual(res_sw["porcentaje_asignacion"], 100.0)

        # Simular aprobación de QA92-SW y luego generar QA92-CD validando choques entre carreras
        horario_sw = Horario.objects.get(pk=res_sw["horario_id"])
        horario_sw.estado = "Aprobado"
        horario_sw.save(update_fields=["estado"])

        res_cd = generar_propuesta_horario_servicio(
            periodo_id=periodo_qa.id, carrera_id=carrera_cd.id
        )
        self.assertTrue(res_cd["generado"])
        self.assertEqual(res_cd["estado"], "Borrador")
        self.assertEqual(res_cd["total_paralelos"], 6)
        # En QA92-CD, el curso QA92-C10 tiene cupo 46 y el aula máxima de teoría es A45 (cap. 45),
        # por lo que el motor debe reportar 5/6 asignados (83.33%) y explicar la causa de capacidad.
        self.assertEqual(res_cd["paralelos_asignados"], 5)
        self.assertEqual(res_cd["porcentaje_asignacion"], 83.33)
        self.assertEqual(len(res_cd["no_asignados"]), 1)
        self.assertEqual(res_cd["no_asignados"][0]["curso_codigo"], "QA92-C10")
        self.assertIn("46", res_cd["no_asignados"][0]["causa"])
        self.assertIn("45", res_cd["no_asignados"][0]["causa"])
        horario_cd = Horario.objects.get(pk=res_cd["horario_id"])
        self.assertEqual(detectar_choques_horario(horario_cd), [])

    def test_vista_web_generar_propuesta_horario(self):
        """Valida el flujo HTTP completo de la pantalla /horarios/ para un Coordinador académico."""
        grupo = Group.objects.get(name="Coordinador académico")
        user = User.objects.create_user(username="coord_test", password="Password123!")
        user.groups.add(grupo)

        demanda = Demanda.objects.create(
            periodo=self.periodo,
            curso=self.curso_prog,
            carrera=self.carrera_sw,
            jornada=self.jornada,
            campus=self.campus,
            num_paralelos=1,
            cupo=25,
        )
        Paralelo.objects.create(demanda=demanda, codigo="P01", cupo=25)

        self.client.force_login(user)
        resp = self.client.post(
            "/horarios/generar/",
            {
                "periodo": self.periodo.id,
                "carrera": self.carrera_sw.id,
                "observacion": "Prueba integración web HU10",
            },
            follow=True,
        )
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Borrador")
        self.assertContains(resp, "100.00%")
        self.assertEqual(Horario.objects.filter(periodo=self.periodo, carrera=self.carrera_sw).count(), 1)
