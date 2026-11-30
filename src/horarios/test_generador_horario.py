"""Pruebas automatizadas del motor de generación de horarios (HU10 / SIPAD-32)."""
from datetime import date, time

from django.contrib.auth.models import Group, User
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

        self.tipo_teoria = TipoUso.objects.create(nombre="Teoría")
        self.tipo_lab = TipoUso.objects.create(nombre="Laboratorio de cómputo")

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

    def test_ejecucion_con_datos_semilla_sprint_sipad_92(self):
        """Ejecuta el comando cargar_datos_qa_sipad y valida la generación sobre los datos semilla."""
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
        )
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Borrador")
        self.assertContains(resp, "100.00%")
        self.assertEqual(Horario.objects.filter(periodo=self.periodo, carrera=self.carrera_sw).count(), 1)

    def test_reglas_base_y_esquema_sipad_51(self):
        """Verifica las 3 reglas base de Edwin, valores NULL de carrera/periodo, TEXTO y formato LISTA."""
        r_max = ReglaAsignacion.objects.get(codigo="MAX_HORAS_CONTINUAS", periodo=None, carrera=None)
        r_pausa = ReglaAsignacion.objects.get(codigo="PAUSA_MINIMA", periodo=None, carrera=None)
        r_dur = ReglaAsignacion.objects.get(codigo="DURACION_HORA_ACADEMICA", periodo=None, carrera=None)

        self.assertEqual(r_max.valor_tipado, 4)
        self.assertEqual(r_pausa.valor_tipado, 15)
        self.assertEqual(r_dur.valor_tipado, 60)

        # Validar soporte de TEXTO y formato LISTA ["LUNES","MARTES"]
        r_texto = ReglaAsignacion.objects.create(
            codigo="OBSERVACION_MOTOR",
            nombre="Observación estándar",
            tipo="PRIORIDAD",
            tipo_valor="TEXTO",
            valor="Generación oficial con reglas SIPAD-51",
        )
        r_lista = ReglaAsignacion.objects.create(
            codigo="DIAS_PREFERIDOS",
            nombre="Días preferidos",
            tipo="PRIORIDAD",
            tipo_valor="LISTA",
            valor='["LUNES","MARTES"]',
        )
        self.assertEqual(r_texto.valor_tipado, "Generación oficial con reglas SIPAD-51")
        self.assertEqual(r_lista.valor_tipado, ["LUNES", "MARTES"])

    def test_precedencia_regla_carrera_sobre_general_y_descarte_restricciones(self):
        """Verifica que la regla específica de carrera prevalece sobre la general y descarta bloques que la incumplen."""
        # Configuramos disponibilidad de docente_1 solo el Lunes de 07:00 a 10:00 (3h)
        DisponibilidadDocente.objects.filter(docente=self.docente_1).delete()
        DisponibilidadDocente.objects.create(
            docente=self.docente_1,
            periodo=self.periodo,
            dia_semana=1,
            hora_inicio=time(7, 0),
            hora_fin=time(10, 0),
        )

        # Creamos dos cursos de 2h de teoría cada uno para el mismo docente en Software (ISW)
        curso_a = Curso.objects.create(codigo="ISW201", nombre="Algoritmos", creditos=2, horas_teoria=2)
        curso_b = Curso.objects.create(codigo="ISW202", nombre="Estructuras", creditos=2, horas_teoria=2)
        DocenteCurso.objects.create(docente=self.docente_1, curso=curso_a)
        DocenteCurso.objects.create(docente=self.docente_1, curso=curso_b)

        # Override específico para carrera ISW: MAX_HORAS_CONTINUAS = 2 (prevalece sobre general = 4)
        # y PAUSA_MINIMA = 30 minutos (prevalece sobre general = 15)
        ReglaAsignacion.objects.create(
            codigo="MAX_HORAS_CONTINUAS",
            nombre="Máx 2h continuas ISW",
            tipo="RESTRICCION",
            carrera=self.carrera_sw,
            tipo_valor="ENTERO",
            valor="2",
        )
        ReglaAsignacion.objects.create(
            codigo="PAUSA_MINIMA",
            nombre="Pausa 30 min ISW",
            tipo="RESTRICCION",
            carrera=self.carrera_sw,
            tipo_valor="ENTERO",
            valor="30",
        )
        # Override específico para carrera ISW: DURACION_HORA_ACADEMICA = 45 minutos
        # Cada curso de 2h académicas dura 90 min (07:00-08:30 y 09:00-10:30, con 30 min de pausa).
        # Como la disponibilidad termina a las 10:00, el segundo curso NO cabe respetando la pausa de 30 min y se descarta.
        ReglaAsignacion.objects.create(
            codigo="DURACION_HORA_ACADEMICA",
            nombre="Hora 45 min ISW",
            tipo="RESTRICCION",
            carrera=self.carrera_sw,
            tipo_valor="ENTERO",
            valor="45",
        )

        dem_a = Demanda.objects.create(
            periodo=self.periodo, curso=curso_a, carrera=self.carrera_sw,
            jornada=self.jornada, campus=self.campus, num_paralelos=1, cupo=20,
        )
        Paralelo.objects.create(demanda=dem_a, codigo="P01", cupo=20)

        dem_b = Demanda.objects.create(
            periodo=self.periodo, curso=curso_b, carrera=self.carrera_sw,
            jornada=self.jornada, campus=self.campus, num_paralelos=1, cupo=20,
        )
        Paralelo.objects.create(demanda=dem_b, codigo="P01", cupo=20)

        resultado = generar_propuesta_horario(periodo=self.periodo, carrera=self.carrera_sw)
        self.assertEqual(resultado.total_paralelos, 2)
        self.assertEqual(resultado.paralelos_asignados, 1)
        self.assertEqual(resultado.porcentaje_asignacion, 50.0)

        # El bloque asignado debe durar 90 minutos (2 horas académicas de 45 min)
        asig = resultado.horario.asignaciones.get()
        self.assertEqual(asig.hora_inicio, time(7, 0))
        self.assertEqual(asig.hora_fin, time(8, 30))

        # Mientras tanto, en Ciencia de Datos (ICD) sigue aplicando la regla general (60 min)
        dem_cd = Demanda.objects.create(
            periodo=self.periodo, curso=curso_a, carrera=self.carrera_cd,
            jornada=self.jornada, campus=self.campus, num_paralelos=1, cupo=20,
        )
        Paralelo.objects.create(demanda=dem_cd, codigo="P01", cupo=20)
        res_cd = generar_propuesta_horario(periodo=self.periodo, carrera=self.carrera_cd)
        asig_cd = res_cd.horario.asignaciones.get()
        self.assertEqual(asig_cd.hora_inicio, time(7, 0))
        self.assertEqual(asig_cd.hora_fin, time(9, 0))


class ExploracionFranjasNoAlineadasTests(TestCase):
    """Reporte PR #78: sesiones de 45 min con pausa de 12 min deben caber en 07:00–08:42.

    07:00–07:45 + pausa 12 + 07:57–08:42 = 102 min exactos. Antes el motor avanzaba
    en pasos de max(5, mcd(45, 12)) = 5 min y nunca probaba 07:57.
    """

    def setUp(self):
        inst = Institucion.objects.create(nombre="UEES")
        fac = Facultad.objects.create(institucion=inst, codigo="FSI", nombre="Sistemas")
        dep = Departamento.objects.create(facultad=fac, nombre="Computación")
        self.campus = Campus.objects.create(institucion=inst, nombre="Samborondón")
        self.carrera = Carrera.objects.create(facultad=fac, codigo="ISW", nombre="Software")
        self.periodo = PeriodoAcademico.objects.create(
            codigo="2027-1", fecha_inicio=date(2027, 4, 5), fecha_fin=date(2027, 8, 20),
        )
        self.jornada = Jornada.objects.create(nombre="Matutina", hora_inicio=time(7, 0), hora_fin=time(13, 0))
        aula = Recurso.objects.create(campus=self.campus, codigo="A-101", capacidad=35)
        aula.tipos_uso.add(TipoUso.objects.create(nombre="Teoría"))
        self.docente = Docente.objects.create(
            departamento=dep, cedula="0910000009", nombres="Ana Ruiz",
            email="aruiz@uees.edu.ec", tipo_contrato="Tiempo completo", carga_maxima=20,
        )
        self.docente.campus.add(self.campus)
        DisponibilidadDocente.objects.create(
            docente=self.docente, periodo=self.periodo, dia_semana=1,
            hora_inicio=time(7, 0), hora_fin=time(8, 42),
        )
        for codigo, valor in (("DURACION_HORA_ACADEMICA", "45"), ("PAUSA_MINIMA", "12"), ("MAX_HORAS_CONTINUAS", "1")):
            ReglaAsignacion.objects.create(
                codigo=codigo, nombre=codigo, tipo="RESTRICCION",
                carrera=self.carrera, tipo_valor="ENTERO", valor=valor,
            )

    def _demanda(self, curso):
        DocenteCurso.objects.create(docente=self.docente, curso=curso)
        demanda = Demanda.objects.create(
            periodo=self.periodo, curso=curso, carrera=self.carrera,
            jornada=self.jornada, campus=self.campus, num_paralelos=1, cupo=20,
        )
        Paralelo.objects.create(demanda=demanda, codigo="P01", cupo=20)

    def _franjas(self, resultado):
        return list(
            resultado.horario.asignaciones.order_by("hora_inicio")
            .values_list("hora_inicio", "hora_fin")
        )

    def test_dos_paralelos_de_45_min_con_pausa_de_12_caben_en_la_ventana(self):
        """Dos paralelos de 1 hora académica (45 min) del mismo docente: ambos se asignan."""
        self._demanda(Curso.objects.create(codigo="ISW301", nombre="Redes", creditos=1, horas_teoria=1))
        self._demanda(Curso.objects.create(codigo="ISW302", nombre="Sistemas Operativos", creditos=1, horas_teoria=1))

        resultado = generar_propuesta_horario(periodo=self.periodo, carrera=self.carrera)

        self.assertEqual(resultado.paralelos_asignados, 2, resultado.no_asignados)
        self.assertEqual(resultado.porcentaje_asignacion, 100.0)
        self.assertEqual(
            self._franjas(resultado),
            [(time(7, 0), time(7, 45)), (time(7, 57), time(8, 42))],
        )

    def test_curso_de_dos_sesiones_de_45_min_con_pausa_de_12(self):
        """Un curso de 2 horas con máximo 1 hora continua se parte en dos sesiones del mismo día."""
        self._demanda(Curso.objects.create(codigo="ISW303", nombre="Compiladores", creditos=2, horas_teoria=2))

        resultado = generar_propuesta_horario(periodo=self.periodo, carrera=self.carrera)

        self.assertEqual(resultado.paralelos_asignados, 1, resultado.no_asignados)
        self.assertEqual(
            self._franjas(resultado),
            [(time(7, 0), time(7, 45)), (time(7, 57), time(8, 42))],
        )

    def test_no_asigna_si_falta_un_minuto(self):
        """Con disponibilidad hasta 08:41 la segunda sesión no cabe respetando la pausa."""
        DisponibilidadDocente.objects.filter(docente=self.docente).update(hora_fin=time(8, 41))
        self._demanda(Curso.objects.create(codigo="ISW301", nombre="Redes", creditos=1, horas_teoria=1))
        self._demanda(Curso.objects.create(codigo="ISW302", nombre="Sistemas Operativos", creditos=1, horas_teoria=1))

        resultado = generar_propuesta_horario(periodo=self.periodo, carrera=self.carrera)

        self.assertEqual(resultado.paralelos_asignados, 1)
        self.assertEqual(len(resultado.no_asignados), 1)
