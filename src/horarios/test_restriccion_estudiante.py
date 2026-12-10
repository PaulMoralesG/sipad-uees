"""Consulta del estudiante limitada a su carrera y nivel (HU14 criterio 4 / SIPAD-153).

Cubre las cuatro salidas del horario publicado: pantalla Mi horario, vista de impresión,
descarga del PDF y API ``/api/horarios/publicado/``.
"""
import datetime as dt
from unittest.mock import patch

from django.contrib.auth.models import Group, User
from django.test import TestCase
from django.urls import reverse

from academico.models import PeriodoAcademico, PlanEstudio, PlanEstudioCurso
from seguridad.models import FichaEstudiante
from seguridad.permisos import alcance_estudiante

from .pdf import construir_pdf_horario
from .tests import EscenarioChoquesHU11, H


class EscenarioEstudiante(EscenarioChoquesHU11):
    """Software: Algoritmos en nivel 1 y Bases de Datos en nivel 3. Ciencia de Datos: Estadística en nivel 1."""

    def setUp(self):
        super().setUp()
        plan_sw = PlanEstudio.objects.create(carrera=self.carrera_sw, codigo="PSW", anio_vigencia=2026)
        PlanEstudioCurso.objects.create(plan=plan_sw, curso=self.curso_1, nivel=1)
        PlanEstudioCurso.objects.create(plan=plan_sw, curso=self.curso_2, nivel=3)
        plan_cd = PlanEstudio.objects.create(carrera=self.carrera_cd, codigo="PCD", anio_vigencia=2026)
        PlanEstudioCurso.objects.create(plan=plan_cd, curso=self.curso_cd, nivel=1)

        self.publicado_sw = self.Horario.objects.create(
            periodo=self.periodo, carrera=self.carrera_sw, version=1, estado="Publicado",
        )
        self.publicado_cd = self.Horario.objects.create(
            periodo=self.periodo, carrera=self.carrera_cd, version=1, estado="Publicado",
        )
        # Algoritmos (Software, nivel 1): lunes 07-09 en A-101 con Luis Pérez.
        self.b_nivel_1 = self.bloque(self.publicado_sw, self.par_sw_1, self.doc_1, self.aula_1, dia=1, inicio=7, fin=9)
        # Bases de Datos (Software, nivel 3): martes 09-11 en A-102 con Elena Gómez.
        self.b_nivel_3 = self.bloque(self.publicado_sw, self.par_sw_2, self.doc_2, self.aula_2, dia=2, inicio=9, fin=11)
        # Estadística (Ciencia de Datos, nivel 1): miércoles 09-11 en A-101 con Luis Pérez.
        self.b_cd = self.bloque(self.publicado_cd, self.par_cd_1, self.doc_1, self.aula_1, dia=3, inicio=9, fin=11)

        self.estudiante = self.usuario("est_153", "Estudiante")
        FichaEstudiante.objects.create(usuario=self.estudiante, carrera=self.carrera_sw, nivel=1)

    def usuario(self, nombre, *roles, email=""):
        usuario = User.objects.create_user(username=nombre, password="Password123!", email=email)
        for rol in roles:
            usuario.groups.add(Group.objects.get(name=rol))
        return usuario

    def bloque(self, horario, paralelo, docente, aula, dia, inicio, fin):
        return self.AsignacionHorario.objects.create(
            horario=horario, paralelo=paralelo, docente=docente, recurso=aula,
            dia_semana=dia, hora_inicio=H(inicio), hora_fin=H(fin),
        )


class AlcanceEstudianteTests(EscenarioEstudiante, TestCase):
    def test_el_estudiante_queda_limitado_a_su_carrera_y_nivel(self):
        alcance = alcance_estudiante(self.estudiante)
        self.assertEqual((alcance.carrera_id, alcance.nivel), (self.carrera_sw.pk, 1))
        self.assertEqual(alcance.cursos_ids, frozenset({self.curso_1.pk}))

    def test_sin_ficha_el_alcance_queda_vacio(self):
        alcance = alcance_estudiante(self.usuario("est_sin_ficha", "Estudiante"))
        self.assertFalse(alcance.tiene_ficha)
        self.assertEqual(alcance.cursos_ids, frozenset())

    def test_docente_y_roles_administrativos_conservan_la_consulta_abierta(self):
        casos = (
            ("Docente",),
            ("Coordinador académico",),
            ("Administrador",),
            ("Estudiante", "Coordinador académico"),
            ("Estudiante", "Administrador"),
        )
        for roles in casos:
            with self.subTest(roles=roles):
                self.assertIsNone(alcance_estudiante(self.usuario(f"u_{'_'.join(r[:4] for r in roles)}", *roles)))
        superusuario = User.objects.create_superuser("root_153", password="Password123!")
        superusuario.groups.add(Group.objects.get(name="Estudiante"))
        self.assertIsNone(alcance_estudiante(superusuario))

    def test_la_ficha_valida_que_el_nivel_exista_en_la_carrera(self):
        from django.core.exceptions import ValidationError

        ficha = FichaEstudiante(usuario=self.usuario("est_nivel", "Estudiante"), carrera=self.carrera_cd, nivel=3)
        with self.assertRaises(ValidationError) as error:
            ficha.full_clean()
        self.assertIn("Niveles disponibles: 1.", str(error.exception))


class PantallaMiHorarioEstudianteTests(EscenarioEstudiante, TestCase):
    def setUp(self):
        super().setUp()
        self.url = reverse("horarios:mi_horario")
        self.client.force_login(self.estudiante)

    def bloques_del(self, contexto):
        return [b for fila in contexto["filas_semana"] for celda in fila["celdas"] for b in celda]

    def test_ve_solo_las_clases_de_su_nivel_sin_selector_de_carrera_ni_nivel(self):
        respuesta = self.client.get(self.url)

        self.assertEqual(respuesta.context["horario"], self.publicado_sw)
        self.assertEqual([b.pk for b in self.bloques_del(respuesta.context)], [self.b_nivel_1.pk])
        self.assertContains(respuesta, "Algoritmos (P01) · A-101", count=2)
        self.assertNotContains(respuesta, "Bases de Datos")
        self.assertNotContains(respuesta, "Estadística")
        self.assertContains(respuesta, "<strong>Carrera:</strong> Software · <strong>Nivel:</strong> 1", html=True)
        self.assertNotContains(respuesta, 'name="carrera"')
        self.assertNotContains(respuesta, 'name="nivel"')

    def test_las_opciones_de_filtro_salen_solo_de_su_nivel(self):
        contexto = self.client.get(self.url).context
        self.assertEqual(contexto["docentes"], [(self.doc_1.pk, "Luis Pérez")])
        self.assertEqual(contexto["aulas"], [(self.aula_1.pk, "A-101")])
        self.assertEqual(contexto["niveles"], [1])
        self.assertEqual([h.pk for h in contexto["horarios"]], [self.publicado_sw.pk])

    def test_ignora_la_carrera_y_el_nivel_manipulados_en_la_url(self):
        respuesta = self.client.get(self.url, {"carrera": self.carrera_cd.pk, "nivel": 3})

        self.assertEqual(respuesta.context["horario"], self.publicado_sw)
        self.assertEqual(respuesta.context["nivel"], 1)
        self.assertEqual([b.pk for b in self.bloques_del(respuesta.context)], [self.b_nivel_1.pk])
        self.assertNotIn("carrera=" + str(self.carrera_cd.pk), respuesta.context["enlace_pdf"])

    def test_un_filtro_de_otro_nivel_no_muestra_clases(self):
        respuesta = self.client.get(self.url, {"aula": self.aula_2.pk, "docente": self.doc_2.pk})
        self.assertEqual(respuesta.context["total_bloques"], 1)
        self.assertIsNone(respuesta.context["aula_id"])
        self.assertIsNone(respuesta.context["docente_id"])

    def test_la_vista_de_impresion_queda_limitada(self):
        respuesta = self.client.get(self.url, {"imprimir": 1, "carrera": self.carrera_cd.pk, "nivel": 3})

        self.assertTemplateUsed(respuesta, "horarios/mi_horario_pdf.html")
        self.assertContains(respuesta, "Nivel 1")
        self.assertContains(respuesta, "Algoritmos (P01) · A-101")
        self.assertNotContains(respuesta, "Bases de Datos")
        self.assertNotContains(respuesta, "Estadística")

    def test_el_pdf_queda_limitado_aunque_se_manipule_la_url(self):
        with patch("horarios.views.construir_pdf_horario", wraps=construir_pdf_horario) as generar:
            respuesta = self.client.get(
                self.url, {"descargar": "pdf", "carrera": self.carrera_cd.pk, "nivel": 3, "aula": self.aula_2.pk},
            )

        self.assertEqual(respuesta.status_code, 200)
        self.assertTrue(b"".join(respuesta.streaming_content).startswith(b"%PDF-"))
        self.assertIn("Horario-ISW-v1.pdf", respuesta["Content-Disposition"])
        contexto = generar.call_args.args[0]
        self.assertEqual(contexto["horario"], self.publicado_sw)
        self.assertEqual(contexto["nivel"], 1)
        self.assertEqual([b.pk for b in self.bloques_del(contexto)], [self.b_nivel_1.pk])

    def test_otro_nivel_de_la_misma_carrera_ve_sus_propias_clases(self):
        ficha = self.estudiante.ficha_estudiante
        ficha.nivel = 3
        ficha.save()

        respuesta = self.client.get(self.url)

        self.assertEqual([b.pk for b in self.bloques_del(respuesta.context)], [self.b_nivel_3.pk])
        self.assertContains(respuesta, "Bases de Datos (P01) · A-102", count=2)
        self.assertNotContains(respuesta, "Algoritmos")

    def test_sin_ficha_avisa_y_no_entrega_ningun_horario(self):
        self.client.force_login(self.usuario("est_sin_ficha", "Estudiante"))

        pantalla = self.client.get(self.url, {"carrera": self.carrera_sw.pk})
        impresion = self.client.get(self.url, {"imprimir": 1})
        pdf = self.client.get(self.url, {"descargar": "pdf"})

        self.assertContains(pantalla, "Tu cuenta no tiene carrera y nivel asignados.")
        self.assertNotContains(pantalla, "Algoritmos")
        self.assertIsNone(pantalla.context["horario"])
        self.assertTemplateUsed(impresion, "horarios/mi_horario.html")
        self.assertNotContains(impresion, "Algoritmos")
        self.assertEqual(pdf.status_code, 403)

    def test_si_su_carrera_no_tiene_publicado_no_ve_el_de_otra(self):
        self.publicado_sw.estado = "Aprobado"
        self.publicado_sw.save(update_fields=["estado"])

        respuesta = self.client.get(self.url)

        self.assertContains(respuesta, "Todavía no hay un horario publicado para tu carrera.")
        self.assertNotContains(respuesta, "Estadística")
        self.assertEqual(self.client.get(self.url, {"descargar": "pdf"}).status_code, 404)

    def test_usa_el_ultimo_periodo_publicado_de_su_carrera(self):
        siguiente = PeriodoAcademico.objects.create(
            codigo="2027-2", fecha_inicio=dt.date(2027, 9, 1), fecha_fin=dt.date(2028, 1, 31),
        )
        nuevo_cd = self.Horario.objects.create(periodo=siguiente, carrera=self.carrera_cd, version=1, estado="Publicado")
        self.bloque(nuevo_cd, self.par_cd_1, self.doc_1, self.aula_2, dia=4, inicio=9, fin=11)

        respuesta = self.client.get(self.url)

        self.assertEqual(respuesta.context["periodo"], self.periodo)
        self.assertEqual(respuesta.context["horario"], self.publicado_sw)

    def test_el_estudiante_docente_conserva_su_nivel_en_pantalla_y_pdf(self):
        self.estudiante.groups.add(Group.objects.get(name="Docente"))
        self.estudiante.email = self.doc_2.email
        self.estudiante.save(update_fields=["email"])
        filtros = {"carrera": self.carrera_cd.pk, "nivel": 3}

        pantalla = self.client.get(self.url, filtros)
        self.assertEqual(pantalla.context["horario"], self.publicado_sw)
        self.assertEqual(pantalla.context["nivel"], 1)
        self.assertEqual([b.pk for b in self.bloques_del(pantalla.context)], [self.b_nivel_1.pk])
        self.assertNotContains(pantalla, 'name="carrera"')

        with patch("horarios.views.construir_pdf_horario", wraps=construir_pdf_horario) as generar:
            pdf = self.client.get(self.url, {**filtros, "descargar": "pdf"})

        self.assertEqual(pdf.status_code, 200)
        self.assertIn("Horario-ISW-v1.pdf", pdf["Content-Disposition"])
        contexto = generar.call_args.args[0]
        self.assertEqual([b.pk for b in self.bloques_del(contexto)], [self.b_nivel_1.pk])


class ApiHorarioPublicadoEstudianteTests(EscenarioEstudiante, TestCase):
    def setUp(self):
        super().setUp()
        self.url = reverse("horario_publicado")
        self.client.force_login(self.estudiante)

    def test_devuelve_solo_su_carrera_y_nivel(self):
        datos = self.client.get(self.url).json()

        self.assertEqual([h["id"] for h in datos["horarios"]], [self.publicado_sw.pk])
        self.assertEqual([a["id"] for a in datos["asignaciones"]], [self.b_nivel_1.pk])
        self.assertEqual(datos["total"], 1)
        self.assertEqual(datos["alcance"], {"carrera_id": self.carrera_sw.pk, "nivel": 1})

    def test_el_estudiante_docente_recibe_su_nivel_con_o_sin_vinculo_docente(self):
        self.estudiante.groups.add(Group.objects.get(name="Docente"))
        for email in ("", self.doc_2.email):
            with self.subTest(vinculo_docente=bool(email)):
                self.estudiante.email = email
                self.estudiante.save(update_fields=["email"])

                respuesta = self.client.get(self.url)
                self.assertEqual(respuesta.status_code, 200)
                datos = respuesta.json()
                self.assertEqual(datos["alcance"], {"carrera_id": self.carrera_sw.pk, "nivel": 1})
                self.assertEqual([a["id"] for a in datos["asignaciones"]], [self.b_nivel_1.pk])

        fuera_de_carrera = self.client.get(self.url, {"carrera": self.carrera_cd.pk})
        self.assertEqual(fuera_de_carrera.status_code, 403)

    def test_pedir_otra_carrera_devuelve_403(self):
        respuesta = self.client.get(self.url, {"carrera": self.carrera_cd.pk})
        self.assertEqual(respuesta.status_code, 403)
        self.assertEqual(respuesta.json(), {"error": "Solo puedes consultar el horario de tu carrera."})

        propia = self.client.get(self.url, {"carrera": self.carrera_sw.pk})
        self.assertEqual(propia.status_code, 200)
        self.assertEqual(propia.json()["total"], 1)

    def test_los_filtros_se_aplican_dentro_de_su_nivel(self):
        otro_nivel = self.client.get(self.url, {"paralelo": self.par_sw_2.pk}).json()
        otra_carrera = self.client.get(self.url, {"paralelo": self.par_cd_1.pk}).json()
        por_docente = self.client.get(self.url, {"docente": self.doc_1.pk}).json()

        self.assertEqual(otro_nivel["total"], 0)
        self.assertEqual(otra_carrera["total"], 0)
        self.assertEqual([a["id"] for a in por_docente["asignaciones"]], [self.b_nivel_1.pk])

    def test_un_periodo_anterior_tambien_queda_limitado(self):
        anterior = PeriodoAcademico.objects.create(
            codigo="2026-2", fecha_inicio=dt.date(2026, 10, 1), fecha_fin=dt.date(2027, 2, 28),
        )
        viejo_sw = self.Horario.objects.create(periodo=anterior, carrera=self.carrera_sw, version=1, estado="Publicado")
        viejo_nivel_1 = self.bloque(viejo_sw, self.par_sw_1, self.doc_1, self.aula_1, dia=5, inicio=7, fin=9)
        self.bloque(viejo_sw, self.par_sw_2, self.doc_2, self.aula_2, dia=5, inicio=9, fin=11)
        viejo_cd = self.Horario.objects.create(periodo=anterior, carrera=self.carrera_cd, version=1, estado="Publicado")
        self.bloque(viejo_cd, self.par_cd_1, self.doc_1, self.aula_2, dia=4, inicio=7, fin=9)

        datos = self.client.get(self.url, {"periodo": anterior.pk}).json()

        self.assertEqual([h["id"] for h in datos["horarios"]], [viejo_sw.pk])
        self.assertEqual([a["id"] for a in datos["asignaciones"]], [viejo_nivel_1.pk])

    def test_sin_ficha_responde_vacio_con_motivo(self):
        self.client.force_login(self.usuario("est_api_sin_ficha", "Estudiante"))

        respuesta = self.client.get(self.url, {"carrera": self.carrera_sw.pk})

        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta.json()["total"], 0)
        self.assertEqual(respuesta.json()["horarios"], [])
        self.assertIn("no tiene carrera y nivel asignados", respuesta.json()["motivo"])

    def test_coordinacion_sigue_viendo_todas_las_carreras(self):
        self.client.force_login(self.usuario("coord_153", "Coordinador académico"))
        datos = self.client.get(self.url).json()
        self.assertEqual(datos["total"], 3)
        self.assertNotIn("alcance", datos)
