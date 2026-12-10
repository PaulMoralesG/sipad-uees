"""Pantalla «Mi horario» según el wireframe HU14 (SIPAD-130)."""
from unittest.mock import patch

from django.contrib.auth.models import Group, User
from django.test import TestCase
from django.urls import reverse

from academico.models import PlanEstudio, PlanEstudioCurso
from seguridad.models import FichaEstudiante

from .pdf import construir_pdf_horario
from .tests import EscenarioChoquesHU11, H


class PantallaMiHorarioTests(EscenarioChoquesHU11, TestCase):
    def setUp(self):
        super().setUp()
        self.url = reverse("horarios:mi_horario")
        self.estudiante = self.usuario("est_130", "Estudiante")
        # La consulta abierta (todas las carreras y niveles) es de Coordinación; el límite
        # del estudiante por carrera y nivel se prueba en test_restriccion_estudiante (SIPAD-153).
        self.client.force_login(self.usuario("coord_130", "Coordinador académico"))

        plan = PlanEstudio.objects.create(carrera=self.carrera_sw, codigo="PSW", anio_vigencia=2026)
        PlanEstudioCurso.objects.create(plan=plan, curso=self.curso_1, nivel=1)
        PlanEstudioCurso.objects.create(plan=plan, curso=self.curso_2, nivel=3)

        self.publicado = self.Horario.objects.create(
            periodo=self.periodo, carrera=self.carrera_sw, version=1, estado="Publicado",
        )
        # Algoritmos (nivel 1, Luis Pérez): lunes 07-09 en A-101. Bases de Datos (nivel 3, Elena Gómez): martes 09-11.
        self.b1 = self.bloque(self.par_sw_1, self.doc_1, self.aula_1, dia=1, inicio=7, fin=9)
        self.b2 = self.bloque(self.par_sw_2, self.doc_2, self.aula_2, dia=2, inicio=9, fin=11)

    def usuario(self, nombre, rol, email=""):
        usuario = User.objects.create_user(username=nombre, password="Password123!", email=email)
        usuario.groups.add(Group.objects.get(name=rol))
        return usuario

    def bloque(self, paralelo, docente, aula, dia, inicio, fin, horario=None):
        return self.AsignacionHorario.objects.create(
            horario=horario or self.publicado, paralelo=paralelo, docente=docente,
            recurso=aula, dia_semana=dia, hora_inicio=H(inicio), hora_fin=H(fin),
        )

    def test_muestra_el_horario_publicado_con_todos_los_filtros(self):
        respuesta = self.client.get(self.url)

        self.assertContains(respuesta, "Horario publicado 2027-1")
        self.assertContains(respuesta, "Carrera: Software")
        self.assertContains(respuesta, "Nivel: 3")
        self.assertContains(respuesta, "Paralelo: P01")
        self.assertContains(respuesta, "Docente: Luis Pérez")
        self.assertContains(respuesta, "Algoritmos (P01) · A-101", count=2)
        self.assertContains(respuesta, "Bases de Datos (P01) · A-102", count=2)
        self.assertContains(respuesta, "Descargar PDF", count=2)
        self.assertContains(respuesta, 'data-dia="5"')

    def test_solo_aparecen_horarios_publicados(self):
        self.publicado.estado = "Aprobado"
        self.publicado.save()

        respuesta = self.client.get(self.url)

        self.assertContains(respuesta, "Todavía no hay un horario publicado.")
        self.assertNotContains(respuesta, "Algoritmos")
        self.assertEqual(self.client.get(self.url, {"descargar": "pdf"}).status_code, 404)

    def test_una_nueva_version_en_borrador_no_reemplaza_a_la_publicada(self):
        borrador = self.Horario.objects.create(
            periodo=self.periodo, carrera=self.carrera_sw, version=2, estado="Borrador",
        )
        self.bloque(self.par_sw_1, self.doc_1, self.aula_2, dia=4, inicio=11, fin=13, horario=borrador)

        respuesta = self.client.get(self.url)

        self.assertContains(respuesta, "Algoritmos (P01) · A-101")
        self.assertNotContains(respuesta, "A-102 ·")
        self.assertEqual(respuesta.context["horario"], self.publicado)

    def test_filtra_por_nivel_paralelo_y_docente(self):
        por_nivel = self.client.get(self.url, {"nivel": 3, "docente": ""})
        self.assertNotContains(por_nivel, "Algoritmos (P01)")
        self.assertContains(por_nivel, "Bases de Datos (P01) · A-102", count=2)

        por_docente = self.client.get(self.url, {"docente": self.doc_1.pk})
        self.assertContains(por_docente, "Algoritmos (P01) · A-101", count=2)
        self.assertNotContains(por_docente, "Bases de Datos (P01)")

        por_paralelo = self.client.get(self.url, {"paralelo": "P02", "docente": ""})
        self.assertEqual(por_paralelo.context["total_bloques"], 2)

    def test_sin_resultados_se_avisa(self):
        respuesta = self.client.get(self.url, {"nivel": 1, "docente": self.doc_2.pk})
        self.assertContains(respuesta, "No hay clases con los filtros elegidos.")

    def test_el_docente_ve_su_horario_y_puede_pedir_todos(self):
        docente = self.usuario("docente_130", "Docente", email="egomez@uees.edu.ec")
        self.client.force_login(docente)

        propio = self.client.get(self.url)
        todos = self.client.get(self.url, {"docente": ""})

        self.assertEqual(propio.context["docente_id"], self.doc_2.pk)
        self.assertContains(propio, "Bases de Datos (P01) · A-102", count=2)
        self.assertNotContains(propio, "Algoritmos (P01)")
        self.assertIsNone(todos.context["docente_id"])
        self.assertContains(todos, "Algoritmos (P01) · A-101", count=2)

    def test_la_semana_se_organiza_por_dia_para_el_movil(self):
        respuesta = self.client.get(self.url, {"docente": ""})

        self.assertEqual(respuesta.context["dia_activo"], 1)
        self.assertContains(respuesta, 'data-panel-dia="2"')
        self.assertContains(respuesta, "07:00 - 09:00")
        self.assertContains(respuesta, "Sin clases este día.")

    def test_la_vista_de_impresion_respeta_los_filtros(self):
        respuesta = self.client.get(self.url, {"imprimir": 1, "nivel": 3, "docente": ""})

        self.assertTemplateUsed(respuesta, "horarios/mi_horario_pdf.html")
        self.assertContains(respuesta, "Horario publicado 2027-1")
        self.assertContains(respuesta, "Nivel 3")
        self.assertContains(respuesta, "Bases de Datos (P01) · A-102")
        self.assertNotContains(respuesta, "Algoritmos (P01)")
        self.assertContains(respuesta, "window.print()")

    def test_el_enlace_del_pdf_conserva_los_filtros(self):
        respuesta = self.client.get(self.url, {"nivel": 3, "docente": ""})
        self.assertIn("nivel=3", respuesta.context["enlace_pdf"])
        self.assertIn("descargar=pdf", respuesta.context["enlace_pdf"])

    def test_filtra_por_aula_en_pantalla_enlace_y_pdf(self):
        filtros = {"aula": self.aula_2.pk, "docente": ""}

        pantalla = self.client.get(self.url, filtros)
        pdf = self.client.get(self.url, {**filtros, "imprimir": 1})

        self.assertContains(pantalla, "Aula: A-102")
        self.assertContains(pantalla, "Bases de Datos (P01) · A-102")
        self.assertNotContains(pantalla, "Algoritmos (P01) · A-101")
        self.assertIn(f"aula={self.aula_2.pk}", pantalla.context["enlace_pdf"])
        self.assertContains(pdf, "· Aula A-102")
        self.assertNotContains(pdf, "Algoritmos (P01) · A-101")

    def test_la_descarga_genera_un_pdf_con_el_mismo_horario_y_filtros(self):
        filtros = {"nivel": 3, "aula": self.aula_2.pk, "docente": ""}
        pantalla = self.client.get(self.url, filtros)
        with patch("horarios.views.construir_pdf_horario", wraps=construir_pdf_horario) as generar:
            respuesta = self.client.get(pantalla.context["enlace_pdf"])

        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta["Content-Type"], "application/pdf")
        self.assertIn("attachment;", respuesta["Content-Disposition"])
        self.assertEqual(respuesta["Cache-Control"], "private, no-store")
        self.assertTrue(b"".join(respuesta.streaming_content).startswith(b"%PDF-"))
        contexto = generar.call_args.args[0]
        self.assertEqual(contexto["horario"], pantalla.context["horario"])
        self.assertEqual(contexto["nivel"], 3)
        self.assertEqual(contexto["aula_id"], self.aula_2.pk)
        bloques = [bloque for fila in contexto["filas_semana"] for celda in fila["celdas"] for bloque in celda]
        self.assertEqual([bloque.recurso_id for bloque in bloques], [self.aula_2.pk])

    def test_valores_invalidos_se_ignoran(self):
        respuesta = self.client.get(self.url, {"carrera": "x", "nivel": "99", "paralelo": "Z", "docente": "abc"})
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta.context["total_bloques"], 2)

    def test_exige_sesion(self):
        self.client.logout()
        self.assertIn("/login/", self.client.get(self.url).url)

    def test_el_menu_y_el_pdf_estan_disponibles_para_los_roles_de_consulta(self):
        for rol in ("Docente", "Estudiante", "Coordinador académico"):
            with self.subTest(rol=rol):
                usuario = self.usuario(f"qa_{rol.split()[0]}", rol)
                if rol == "Estudiante":
                    FichaEstudiante.objects.create(usuario=usuario, carrera=self.carrera_sw, nivel=3)
                self.client.force_login(usuario)
                self.assertContains(self.client.get(reverse("inicio")), ">Mi horario<")
                pantalla = self.client.get(self.url, {"aula": self.aula_2.pk})
                pdf = self.client.get(pantalla.context["enlace_pdf"])
                self.assertContains(pantalla, "Bases de Datos (P01) · A-102")
                self.assertEqual(pdf["Content-Type"], "application/pdf")
                self.assertTrue(b"".join(pdf.streaming_content).startswith(b"%PDF-"))

    def test_estudiante_abre_mi_horario_desde_inicio_sin_otros_modulos(self):
        self.client.force_login(self.estudiante)
        respuesta = self.client.get(reverse("inicio"))
        self.assertEqual(respuesta.context["mi_horario_url"], self.url)
        self.assertContains(respuesta, f'<a class="btn btn-primary" href="{self.url}">Mi horario</a>', html=True)

    def test_el_menu_y_las_rutas_requieren_un_rol_de_consulta(self):
        self.client.force_login(self.usuario("dir_130", "Director de carrera"))
        self.assertNotContains(self.client.get(reverse("inicio")), ">Mi horario<")
        self.assertEqual(self.client.get(self.url).status_code, 403)
        self.assertEqual(self.client.get(self.url, {"imprimir": 1}).status_code, 403)
        self.assertEqual(self.client.get(self.url, {"descargar": "pdf"}).status_code, 403)

    def test_otra_carrera_publicada_aparece_en_el_selector(self):
        publicado_cd = self.Horario.objects.create(
            periodo=self.periodo, carrera=self.carrera_cd, version=1, estado="Publicado",
        )
        self.bloque(self.par_cd_1, self.doc_1, self.aula_1, dia=3, inicio=9, fin=11, horario=publicado_cd)

        respuesta = self.client.get(self.url, {"carrera": self.carrera_cd.pk})

        self.assertContains(respuesta, "Carrera: Ciencia de Datos")
        self.assertContains(respuesta, "Carrera: Software")
        self.assertContains(respuesta, "Estadística (P01) · A-101")
