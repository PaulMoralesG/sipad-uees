import datetime as dt

from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.test import SimpleTestCase, TestCase

from academico.models import Carrera, Facultad, Institucion, PeriodoAcademico

from .models import ReglaAsignacion
from .motor import obtener_regla, se_solapan

H = dt.time


class ChoquesTests(SimpleTestCase):
    def test_solapamiento_mismo_dia(self):
        self.assertTrue(se_solapan(1, H(8), H(10), 1, H(9), H(11)))

    def test_franjas_contiguas_no_chocan(self):
        self.assertFalse(se_solapan(1, H(8), H(9), 1, H(9), H(10)))

    def test_distinto_dia_no_choca(self):
        self.assertFalse(se_solapan(1, H(8), H(10), 2, H(8), H(10)))


class ReglaAsignacionTests(TestCase):
    def test_reglas_base_cargadas_por_la_migracion(self):
        maximo = ReglaAsignacion.objects.get(codigo="MAX_HORAS_CONTINUAS", periodo=None, carrera=None)
        pausa = ReglaAsignacion.objects.get(codigo="PAUSA_MINIMA", periodo=None, carrera=None)
        hora = ReglaAsignacion.objects.get(codigo="DURACION_HORA_ACADEMICA", periodo=None, carrera=None)
        self.assertEqual(maximo.valor_tipado, 4)
        self.assertEqual(pausa.valor_tipado, 15)
        self.assertEqual((hora.valor_tipado, hora.unidad), (60, "minutos"))

    def test_unicidad_con_periodo_y_carrera_nulos(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            ReglaAsignacion.objects.create(
                codigo="MAX_HORAS_CONTINUAS", nombre="Duplicada", tipo="RESTRICCION",
                tipo_valor="ENTERO", valor="5",
            )

    def test_misma_regla_para_otra_carrera_si_se_permite(self):
        inst = Institucion.objects.create(nombre="UEES")
        fac = Facultad.objects.create(institucion=inst, codigo="F1", nombre="Facultad")
        carrera = Carrera.objects.create(facultad=fac, codigo="C1", nombre="Ingeniería")
        ReglaAsignacion.objects.create(
            codigo="MAX_HORAS_CONTINUAS", nombre="Específica", tipo="RESTRICCION",
            tipo_valor="ENTERO", valor="3", carrera=carrera,
        )
        with self.assertRaises(IntegrityError), transaction.atomic():
            ReglaAsignacion.objects.create(
                codigo="MAX_HORAS_CONTINUAS", nombre="Repetida", tipo="RESTRICCION",
                tipo_valor="ENTERO", valor="2", carrera=carrera,
            )

    def test_valor_se_convierte_segun_el_tipo(self):
        lista = ReglaAsignacion(codigo="X", nombre="x", tipo="PRIORIDAD", tipo_valor="LISTA", valor='["LUNES","MARTES"]')
        booleano = ReglaAsignacion(codigo="Y", nombre="y", tipo="PRIORIDAD", tipo_valor="BOOLEANO", valor="true")
        self.assertEqual(lista.valor_tipado, ["LUNES", "MARTES"])
        self.assertIs(booleano.valor_tipado, True)

    def test_valor_invalido_no_pasa_la_validacion(self):
        regla = ReglaAsignacion(codigo="Z", nombre="z", tipo="RESTRICCION", tipo_valor="ENTERO", valor="cuatro")
        with self.assertRaises(ValidationError):
            regla.full_clean()

    def test_precedencia_selector_reglas_motor(self):
        inst = Institucion.objects.create(nombre="UEES")
        fac = Facultad.objects.create(institucion=inst, codigo="F1", nombre="Facultad")
        carrera_a = Carrera.objects.create(facultad=fac, codigo="C1", nombre="Ingeniería")
        carrera_b = Carrera.objects.create(facultad=fac, codigo="C2", nombre="Derecho")

        periodo_1 = PeriodoAcademico.objects.create(
            codigo="2026-1", fecha_inicio=dt.date(2026, 5, 1), fecha_fin=dt.date(2026, 8, 31)
        )
        periodo_2 = PeriodoAcademico.objects.create(
            codigo="2026-2", fecha_inicio=dt.date(2026, 9, 1), fecha_fin=dt.date(2026, 12, 20)
        )

        # 1. Sin overrides: aplica la regla general cargada por migración (valor = 4)
        self.assertEqual(obtener_regla("MAX_HORAS_CONTINUAS", periodo=periodo_1, carrera=carrera_a), 4)

        # 2. Override solo por período (prioridad 3 > general 4)
        ReglaAsignacion.objects.create(
            codigo="MAX_HORAS_CONTINUAS", nombre="Por período", tipo="RESTRICCION",
            tipo_valor="ENTERO", valor="3", periodo=periodo_1,
        )
        self.assertEqual(obtener_regla("MAX_HORAS_CONTINUAS", periodo=periodo_1, carrera=carrera_a), 3)
        # Otro período sigue usando la general
        self.assertEqual(obtener_regla("MAX_HORAS_CONTINUAS", periodo=periodo_2, carrera=carrera_a), 4)

        # 3. Override solo por carrera (prioridad 2 > solo período 3)
        ReglaAsignacion.objects.create(
            codigo="MAX_HORAS_CONTINUAS", nombre="Por carrera", tipo="RESTRICCION",
            tipo_valor="ENTERO", valor="2", carrera=carrera_a,
        )
        self.assertEqual(obtener_regla("MAX_HORAS_CONTINUAS", periodo=periodo_1, carrera=carrera_a), 2)
        # Otra carrera en periodo_1 mantiene el override de período (3)
        self.assertEqual(obtener_regla("MAX_HORAS_CONTINUAS", periodo=periodo_1, carrera=carrera_b), 3)

        # 4. Override carrera + período (prioridad 1 > solo carrera 2)
        ReglaAsignacion.objects.create(
            codigo="MAX_HORAS_CONTINUAS", nombre="Carrera y período", tipo="RESTRICCION",
            tipo_valor="ENTERO", valor="1", periodo=periodo_1, carrera=carrera_a,
        )
        self.assertEqual(obtener_regla("MAX_HORAS_CONTINUAS", periodo=periodo_1, carrera=carrera_a), 1)
        # Misma carrera en otro período cae a solo carrera (2)
        self.assertEqual(obtener_regla("MAX_HORAS_CONTINUAS", periodo=periodo_2, carrera=carrera_a), 2)

    def test_selector_ignora_reglas_inactivas_y_usa_default(self):
        ReglaAsignacion.objects.create(
            codigo="REGLA_EXPERIMENTAL", nombre="Inactiva", tipo="PRIORIDAD",
            tipo_valor="ENTERO", valor="99", activa=False,
        )
        self.assertIsNone(obtener_regla("REGLA_EXPERIMENTAL"))
        self.assertEqual(obtener_regla("REGLA_EXPERIMENTAL", default=10), 10)

class DeteccionChoquesHU11Tests(TestCase):
    """Pruebas unitarias e integración para HU11 - Detectar choques de horario (SIPAD-33, SIPAD-53, SIPAD-54)."""

    def setUp(self):
        from academico.models import Campus, Curso, Departamento, Docente, Jornada, Recurso
        from demanda.models import Demanda, Paralelo
        from .models import AsignacionHorario, Horario

        self.inst = Institucion.objects.create(nombre="UEES", ruc="0990000000001")
        self.fac = Facultad.objects.create(institucion=self.inst, codigo="FSI", nombre="Sistemas")
        self.dep = Departamento.objects.create(facultad=self.fac, nombre="Computación")
        self.campus = Campus.objects.create(institucion=self.inst, nombre="Samborondón")

        self.carrera_sw = Carrera.objects.create(facultad=self.fac, codigo="ISW", nombre="Software")
        self.carrera_cd = Carrera.objects.create(facultad=self.fac, codigo="ICD", nombre="Ciencia de Datos")

        self.periodo = PeriodoAcademico.objects.create(
            codigo="2027-1",
            fecha_inicio=dt.date(2027, 4, 1),
            fecha_fin=dt.date(2027, 8, 31),
        )
        self.jornada = Jornada.objects.create(nombre="Matutina", hora_inicio=H(7, 0), hora_fin=H(13, 0))

        self.aula_1 = Recurso.objects.create(campus=self.campus, codigo="A-101", capacidad=35)
        self.aula_2 = Recurso.objects.create(campus=self.campus, codigo="A-102", capacidad=35)

        self.doc_1 = Docente.objects.create(
            departamento=self.dep, cedula="0910000011", nombres="Luis Pérez",
            email="lperez@uees.edu.ec", tipo_contrato="Tiempo completo", carga_maxima=20,
        )
        self.doc_2 = Docente.objects.create(
            departamento=self.dep, cedula="0910000012", nombres="Elena Gómez",
            email="egomez@uees.edu.ec", tipo_contrato="Tiempo completo", carga_maxima=20,
        )

        self.curso_1 = Curso.objects.create(codigo="ISW101", nombre="Algoritmos", creditos=4, horas_teoria=4)
        self.curso_2 = Curso.objects.create(codigo="ISW102", nombre="Bases de Datos", creditos=4, horas_teoria=4)
        self.curso_cd = Curso.objects.create(codigo="ICD101", nombre="Estadística", creditos=4, horas_teoria=4)

        dem_1 = Demanda.objects.create(
            periodo=self.periodo, curso=self.curso_1, carrera=self.carrera_sw,
            jornada=self.jornada, campus=self.campus, num_paralelos=1, cupo=30,
        )
        self.par_sw_1 = Paralelo.objects.create(demanda=dem_1, codigo="P01", cupo=30)

        dem_2 = Demanda.objects.create(
            periodo=self.periodo, curso=self.curso_2, carrera=self.carrera_sw,
            jornada=self.jornada, campus=self.campus, num_paralelos=1, cupo=30,
        )
        self.par_sw_2 = Paralelo.objects.create(demanda=dem_2, codigo="P01", cupo=30)

        dem_cd = Demanda.objects.create(
            periodo=self.periodo, curso=self.curso_cd, carrera=self.carrera_cd,
            jornada=self.jornada, campus=self.campus, num_paralelos=1, cupo=30,
        )
        self.par_cd_1 = Paralelo.objects.create(demanda=dem_cd, codigo="P01", cupo=30)

        self.Horario = Horario
        self.AsignacionHorario = AsignacionHorario

    def test_detecta_choques_internos_de_docente_aula_y_paralelo_en_propuesta(self):
        from .motor.choques import detectar_choques_horario

        borrador = self.Horario.objects.create(
            periodo=self.periodo, carrera=self.carrera_sw, version=1, estado="Borrador"
        )
        # Bloque base: Lunes 08:00-10:00, doc_1, aula_1, par_sw_1
        a1 = self.AsignacionHorario.objects.create(
            horario=borrador, paralelo=self.par_sw_1, docente=self.doc_1,
            recurso=self.aula_1, dia_semana=1, hora_inicio=H(8, 0), hora_fin=H(10, 0),
        )
        # Bloque 2: Lunes 09:00-11:00 -> cruza DOCENTE (doc_1), AULA (aula_1) y PARALELO (par_sw_1)
        a2 = self.AsignacionHorario.objects.create(
            horario=borrador, paralelo=self.par_sw_1, docente=self.doc_1,
            recurso=self.aula_1, dia_semana=1, hora_inicio=H(9, 0), hora_fin=H(11, 0),
        )

        choques = detectar_choques_horario(borrador, incluir_vigentes_periodo=False)
        tipos = {c.tipo for c in choques}
        self.assertEqual(tipos, {"DOCENTE", "AULA", "PARALELO"})
        self.assertTrue(all(c.origen == "BORRADOR" for c in choques))
        self.assertTrue(all({c.asignacion_a_id, c.asignacion_b_id} == {a1.id, a2.id} for c in choques))

    def test_detecta_choques_contra_vigentes_sipad_53_y_54_e_ignora_rechazados(self):
        from .motor.choques import detectar_choques_horario

        # Horario Aprobado vigente en Ciencia de Datos (Lunes 08:00-10:00, doc_1, aula_1)
        aprobado_cd = self.Horario.objects.create(
            periodo=self.periodo, carrera=self.carrera_cd, version=1, estado="Aprobado"
        )
        self.AsignacionHorario.objects.create(
            horario=aprobado_cd, paralelo=self.par_cd_1, docente=self.doc_1,
            recurso=self.aula_1, dia_semana=1, hora_inicio=H(8, 0), hora_fin=H(10, 0),
        )

        # Horario Rechazado en Ciencia de Datos (Martes 08:00-10:00, doc_2, aula_2) -> NO es vigente (SIPAD-53)
        rechazado_cd = self.Horario.objects.create(
            periodo=self.periodo, carrera=self.carrera_cd, version=2, estado="Rechazado"
        )
        self.AsignacionHorario.objects.create(
            horario=rechazado_cd, paralelo=self.par_cd_1, docente=self.doc_2,
            recurso=self.aula_2, dia_semana=2, hora_inicio=H(8, 0), hora_fin=H(10, 0),
        )

        # Propuesta en Borrador de Software:
        # - Lunes 09:00-11:00 choca con aprobado_cd (DOCENTE y AULA)
        # - Martes 08:00-10:00 coincide con rechazado_cd pero NO debe marcar choque
        borrador_sw = self.Horario.objects.create(
            periodo=self.periodo, carrera=self.carrera_sw, version=1, estado="Borrador"
        )
        self.AsignacionHorario.objects.create(
            horario=borrador_sw, paralelo=self.par_sw_1, docente=self.doc_1,
            recurso=self.aula_1, dia_semana=1, hora_inicio=H(9, 0), hora_fin=H(11, 0),
        )
        self.AsignacionHorario.objects.create(
            horario=borrador_sw, paralelo=self.par_sw_2, docente=self.doc_2,
            recurso=self.aula_2, dia_semana=2, hora_inicio=H(8, 0), hora_fin=H(10, 0),
        )

        choques = detectar_choques_horario(borrador_sw)
        self.assertEqual(len(choques), 2)
        self.assertEqual({c.tipo for c in choques}, {"DOCENTE", "AULA"})
        self.assertTrue(all(c.origen == "APROBADO" for c in choques))

    def test_excluye_bloque_que_se_esta_reemplazando_sipad_54(self):
        from .motor.choques import detectar_choques_asignacion, detectar_choques_horario

        borrador = self.Horario.objects.create(
            periodo=self.periodo, carrera=self.carrera_sw, version=1, estado="Borrador"
        )
        bloque_original = self.AsignacionHorario.objects.create(
            horario=borrador, paralelo=self.par_sw_1, docente=self.doc_1,
            recurso=self.aula_1, dia_semana=1, hora_inicio=H(8, 0), hora_fin=H(10, 0),
        )

        # Reemplazo del mismo bloque desplazado 1 hora (09:00-11:00): solapa con su versión anterior,
        # pero al excluir bloque_original.id no reporta falso choque.
        bloque_reemplazo = self.AsignacionHorario(
            horario=borrador, paralelo=self.par_sw_1, docente=self.doc_1,
            recurso=self.aula_1, dia_semana=1, hora_inicio=H(9, 0), hora_fin=H(11, 0),
        )
        choques_bloque = detectar_choques_asignacion(
            bloque_reemplazo,
            excluir_asignacion_id=bloque_original.id,
        )
        self.assertEqual(choques_bloque, [])

        # También excluido al evaluar el horario completo
        choques_horario = detectar_choques_horario(
            borrador,
            excluir_asignacion_id=bloque_original.id,
        )
        self.assertEqual(choques_horario, [])

    def test_publicado_reemplaza_aprobado_anterior_sipad_53_y_servicio(self):
        from .services import verificar_choques_horario_servicio

        # v1 Aprobado (Lunes 08:00-10:00) queda reemplazado por v2 Publicado (Miércoles 08:00-10:00)
        v1_aprobado = self.Horario.objects.create(
            periodo=self.periodo, carrera=self.carrera_cd, version=1, estado="Aprobado"
        )
        self.AsignacionHorario.objects.create(
            horario=v1_aprobado, paralelo=self.par_cd_1, docente=self.doc_1,
            recurso=self.aula_1, dia_semana=1, hora_inicio=H(8, 0), hora_fin=H(10, 0),
        )

        v2_publicado = self.Horario.objects.create(
            periodo=self.periodo, carrera=self.carrera_cd, version=2, estado="Publicado"
        )
        self.AsignacionHorario.objects.create(
            horario=v2_publicado, paralelo=self.par_cd_1, docente=self.doc_1,
            recurso=self.aula_1, dia_semana=3, hora_inicio=H(8, 0), hora_fin=H(10, 0),
        )

        borrador_sw = self.Horario.objects.create(
            periodo=self.periodo, carrera=self.carrera_sw, version=1, estado="Borrador"
        )
        # Lunes 08:00-10:00 ya no debe chocar con v1_aprobado
        self.AsignacionHorario.objects.create(
            horario=borrador_sw, paralelo=self.par_sw_1, docente=self.doc_1,
            recurso=self.aula_1, dia_semana=1, hora_inicio=H(8, 0), hora_fin=H(10, 0),
        )
        res_sin_choques = verificar_choques_horario_servicio(horario_id=borrador_sw.id)
        self.assertFalse(res_sin_choques["tiene_choques"])

        # Miércoles 08:00-10:00 sí debe chocar con v2_publicado
        self.AsignacionHorario.objects.create(
            horario=borrador_sw, paralelo=self.par_sw_2, docente=self.doc_1,
            recurso=self.aula_2, dia_semana=3, hora_inicio=H(8, 0), hora_fin=H(10, 0),
        )
        res_con_choques = verificar_choques_horario_servicio(horario_id=borrador_sw.id)
        self.assertTrue(res_con_choques["tiene_choques"])
        self.assertEqual(res_con_choques["total_choques"], 1)
        self.assertEqual(res_con_choques["choques"][0]["tipo"], "DOCENTE")
        self.assertEqual(res_con_choques["choques"][0]["origen"], "PUBLICADO")

    def test_vista_calendario_marca_choques_en_rojo_criterio_1_hu11(self):
        """Criterio 1 HU11: Los choques se marcan en rojo en la vista calendario."""
        from django.contrib.auth.models import Group, User

        grupo = Group.objects.get(name="Coordinador académico")
        user = User.objects.create_user(username="coord_hu11", password="Password123!")
        user.groups.add(grupo)

        borrador = self.Horario.objects.create(
            periodo=self.periodo, carrera=self.carrera_sw, version=1, estado="Borrador"
        )
        self.AsignacionHorario.objects.create(
            horario=borrador, paralelo=self.par_sw_1, docente=self.doc_1,
            recurso=self.aula_1, dia_semana=1, hora_inicio=H(8, 0), hora_fin=H(10, 0),
        )
        self.AsignacionHorario.objects.create(
            horario=borrador, paralelo=self.par_sw_2, docente=self.doc_1,
            recurso=self.aula_2, dia_semana=1, hora_inicio=H(9, 0), hora_fin=H(11, 0),
        )

        self.client.force_login(user)
        resp = self.client.get(f"/horarios/{borrador.id}/calendario/")
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "bloque-choque")
        self.assertContains(resp, "Alertas de choques detectados")
        self.assertContains(resp, "No se puede enviar a aprobación")

    def test_no_se_puede_enviar_a_aprobacion_un_horario_con_choques_criterio_2_hu11(self):
        """Criterio 2 HU11: No se puede enviar a aprobación un horario con choques; sin choques sí pasa a En revisión."""
        from django.contrib.auth.models import Group, User
        from .services import enviar_horario_a_revision_servicio

        grupo = Group.objects.get(name="Coordinador académico")
        user = User.objects.create_user(username="coord_envio", password="Password123!")
        user.groups.add(grupo)

        borrador = self.Horario.objects.create(
            periodo=self.periodo, carrera=self.carrera_sw, version=1, estado="Borrador"
        )
        a1 = self.AsignacionHorario.objects.create(
            horario=borrador, paralelo=self.par_sw_1, docente=self.doc_1,
            recurso=self.aula_1, dia_semana=1, hora_inicio=H(8, 0), hora_fin=H(10, 0),
        )
        a2 = self.AsignacionHorario.objects.create(
            horario=borrador, paralelo=self.par_sw_2, docente=self.doc_1,
            recurso=self.aula_2, dia_semana=1, hora_inicio=H(9, 0), hora_fin=H(11, 0),
        )

        # 1. Intento vía servicio y vía POST web con choques -> bloqueado, permanece en Borrador
        res_bloqueado = enviar_horario_a_revision_servicio(horario_id=borrador.id, usuario=user)
        self.assertFalse(res_bloqueado["enviado"])
        self.assertEqual(res_bloqueado["total_choques"], 1)
        borrador.refresh_from_db()
        self.assertEqual(borrador.estado, "Borrador")

        self.client.force_login(user)
        resp_post = self.client.post(f"/horarios/{borrador.id}/enviar-revision/")
        self.assertEqual(resp_post.status_code, 302)
        borrador.refresh_from_db()
        self.assertEqual(borrador.estado, "Borrador")

        # 2. Al corregir el choque (mover a2 al Martes), ahora sí permite enviar a aprobación ('En revisión')
        a2.dia_semana = 2
        a2.save(update_fields=["dia_semana"])

        resp_ok = self.client.post(f"/horarios/{borrador.id}/enviar-revision/")
        self.assertEqual(resp_ok.status_code, 302)
        borrador.refresh_from_db()
        self.assertEqual(borrador.estado, "En revisión")


class ParametrizacionReglasHU16Tests(TestCase):
    """Pruebas de aceptación para HU16 - Parametrizar reglas del generador (RF17)."""

    def setUp(self):
        from django.contrib.auth.models import Group, User
        from academico.models import Campus, Curso, Departamento, Docente, DocenteCurso, Jornada, Recurso, TipoUso
        from demanda.models import Demanda, Paralelo
        from disponibilidad.models import DisponibilidadDocente

        grupo = Group.objects.get(name="Coordinador académico")
        self.user = User.objects.create_user(username="coord_hu16", password="Password123!")
        self.user.groups.add(grupo)

        self.inst = Institucion.objects.create(nombre="UEES", ruc="0990000000001")
        self.fac = Facultad.objects.create(institucion=self.inst, codigo="FSI", nombre="Sistemas")
        self.dep = Departamento.objects.create(facultad=self.fac, nombre="Computación")
        self.campus = Campus.objects.create(institucion=self.inst, nombre="Samborondón")
        self.carrera = Carrera.objects.create(facultad=self.fac, codigo="ISW", nombre="Software")
        self.periodo = PeriodoAcademico.objects.create(
            codigo="2027-1", fecha_inicio=dt.date(2027, 4, 1), fecha_fin=dt.date(2027, 8, 31)
        )
        self.jornada = Jornada.objects.create(nombre="Matutina", hora_inicio=H(7, 0), hora_fin=H(13, 0))

        tipo_t = TipoUso.objects.create(nombre="Teoría")
        aula = Recurso.objects.create(campus=self.campus, codigo="A-101", capacidad=35)
        aula.tipos_uso.add(tipo_t)

        doc = Docente.objects.create(
            departamento=self.dep, cedula="0910000099", nombres="Carlos Ruiz",
            email="cruiz@uees.edu.ec", tipo_contrato="Tiempo completo", carga_maxima=20,
        )
        doc.campus.add(self.campus)

        # Curso de 4 horas de teoría en un solo día (Lunes 07:00-11:00)
        curso = Curso.objects.create(codigo="ISW401", nombre="Arquitectura", creditos=4, horas_teoria=4)
        DocenteCurso.objects.create(docente=doc, curso=curso)
        DisponibilidadDocente.objects.create(
            docente=doc, periodo=self.periodo, dia_semana=1, hora_inicio=H(7, 0), hora_fin=H(11, 0)
        )
        dem = Demanda.objects.create(
            periodo=self.periodo, curso=curso, carrera=self.carrera,
            jornada=self.jornada, campus=self.campus, num_paralelos=1, cupo=25,
        )
        Paralelo.objects.create(demanda=dem, codigo="P01", cupo=25)

    def test_activar_desactivar_regla_sin_codigo_y_aplicacion_en_siguiente_generacion(self):
        """Verifica Criterios 1 y 2 de HU16 (RF17): toggle web de regla y efecto inmediato en siguiente corrida."""
        from .motor.generador import generar_propuesta_horario

        self.client.force_login(self.user)

        # 1. El coordinador crea desde la vista web /horarios/reglas/ una restricción específica de carrera:
        #    MAX_HORAS_CONTINUAS = 2 (activa=True). Como el docente solo tiene 1 día de 4h y no tiene otro día
        #    para el segundo bloque de 2h, la generación v1 NO puede asignar el paralelo.
        resp_create = self.client.post(
            "/horarios/reglas/",
            {
                "codigo": "MAX_HORAS_CONTINUAS",
                "nombre": "Máximo 2h continuas Software",
                "tipo": "RESTRICCION",
                "periodo": "",
                "carrera": self.carrera.id,
                "tipo_valor": "ENTERO",
                "valor": "2",
                "unidad": "horas académicas",
                "descripcion": "Política interna de carrera",
                "activa": "on",
            },
        )
        self.assertEqual(resp_create.status_code, 302)
        regla_carrera = ReglaAsignacion.objects.get(codigo="MAX_HORAS_CONTINUAS", carrera=self.carrera)
        self.assertTrue(regla_carrera.activa)

        res_v1 = generar_propuesta_horario(periodo=self.periodo, carrera=self.carrera)
        self.assertEqual(res_v1.horario.version, 1)
        self.assertEqual(res_v1.paralelos_asignados, 0)

        # 2. El coordinador desactiva esa regla desde la interfaz web (/horarios/reglas/<id>/toggle/) sin tocar código
        resp_toggle = self.client.post(f"/horarios/reglas/{regla_carrera.id}/toggle/")
        self.assertEqual(resp_toggle.status_code, 302)
        regla_carrera.refresh_from_db()
        self.assertFalse(regla_carrera.activa)

        # 3. En la siguiente generación (v2), aplica la regla general (4h continuas) y el paralelo SÍ se asigna (100%)
        res_v2 = generar_propuesta_horario(periodo=self.periodo, carrera=self.carrera)
        self.assertEqual(res_v2.horario.version, 2)
        self.assertEqual(res_v2.paralelos_asignados, 1)
        self.assertEqual(res_v2.porcentaje_asignacion, 100.0)
