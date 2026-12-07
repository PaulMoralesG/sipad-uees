"""Accesibilidad base de las pantallas (SIPAD-148)."""
import re

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from horarios.models import ReglaAsignacion
from horarios.tests import EscenarioChoquesHU11, H


class AccesibilidadBaseTests(EscenarioChoquesHU11, TestCase):
    PANTALLAS = (
        "inicio", "academico:estructura_index", "academico:oferta_index", "academico:recurso_lista",
        "academico:periodo_lista", "academico:docente_lista", "demanda:index",
        "usuarios", "horarios:reglas_index", "horarios:index", "horarios:mi_horario",
    )

    def setUp(self):
        super().setUp()
        self.admin = User.objects.create_superuser(username="admin_148", password="Password123!")
        self.client.force_login(self.admin)

    def pagina(self, nombre, *args):
        respuesta = self.client.get(reverse(nombre, args=args))
        self.assertEqual(respuesta.status_code, 200, nombre)
        return respuesta.content.decode()

    def test_el_enlace_para_saltar_al_contenido_lleva_al_main(self):
        for nombre in ("inicio", "academico:estructura_index"):
            html = self.pagina(nombre)
            self.assertIn('<a class="saltar-contenido" href="#contenido">Saltar al contenido</a>', html)
            self.assertIn('<main id="contenido" tabindex="-1"', html)

    def test_el_ingreso_tambien_tiene_el_enlace(self):
        self.client.logout()

        html = self.client.get(reverse("login")).content.decode()

        self.assertIn('href="#contenido"', html)
        self.assertNotIn("autofocus", html)
        self.assertIn('<main id="contenido" tabindex="-1">', html)

    def test_inicio_tiene_un_solo_h1(self):
        html = self.pagina("inicio")

        self.assertEqual(html.count("<h1"), 1)
        self.assertIn("Bienvenido", html.split("<h1")[1])

    def test_ninguna_pantalla_tiene_encabezados_de_tabla_sin_scope_ni_tablas_sin_nombre(self):
        for nombre in self.PANTALLAS:
            html = self.pagina(nombre)
            with self.subTest(pantalla=nombre):
                self.assertEqual(re.findall(r"<th(?=[ >])(?![^>]*\bscope=)[^>]*>", html), [])
                self.assertEqual(
                    [t for t in re.findall(r"<table\b[^>]*>", html) if "aria-label" not in t], [],
                )

    def test_aprobacion_nombra_el_calendario_y_el_detalle_de_choques(self):
        horario = self.Horario.objects.create(
            periodo=self.periodo, carrera=self.carrera_sw, version=1, estado="En revisión",
        )
        for paralelo in (self.par_sw_1, self.par_sw_2):
            self.AsignacionHorario.objects.create(
                horario=horario, paralelo=paralelo, docente=self.doc_1, recurso=self.aula_1,
                dia_semana=1, hora_inicio=H(7), hora_fin=H(9),
            )

        for nombre, args in (("horarios:aprobacion_lista", ()), ("horarios:aprobacion_detalle", (horario.pk,))):
            html = self.pagina(nombre, *args)
            with self.subTest(pantalla=nombre):
                self.assertTrue(re.search(r'<table\b', html))
                self.assertFalse(re.search(r'<table\b(?![^>]*aria-label=)|<th\b(?![^>]*scope=)', html))
        self.assertIn('aria-label="Detalle de choques"', html)

    def test_el_titulo_de_crear_y_editar_no_se_repite(self):
        regla = ReglaAsignacion.objects.get(codigo="PAUSA_MINIMA")
        grupos = (
            (("academico:periodo_lista", ()), ("academico:periodo_crear", ()),
             ("academico:periodo_editar", (self.periodo.pk,)), ("academico:jornada_crear", ())),
            (("academico:docente_lista", ()), ("academico:docente_crear", ()),
             ("academico:docente_editar", (self.doc_1.pk,))),
            (("academico:recurso_lista", ()), ("academico:recurso_crear", ()),
             ("academico:recurso_editar", (self.aula_1.pk,))),
            (("horarios:reglas_index", ()), ("horarios:regla_editar", (regla.pk,))),
        )
        for grupo in grupos:
            with self.subTest(grupo=grupo[0][0]):
                titulos = [
                    re.search(r"<title>(.*?)</title>", self.pagina(nombre, *args), re.S).group(1)
                    for nombre, args in grupo
                ]
                self.assertEqual(len(set(titulos)), len(grupo))

    def test_el_foco_visible_esta_definido_en_las_hojas_de_estilo(self):
        from django.contrib.staticfiles import finders

        for hoja in ("css/sipad.css", "css/login.css"):
            with open(finders.find(hoja), encoding="utf-8") as archivo:
                css = archivo.read()
            self.assertIn("a:focus-visible", css, hoja)
            self.assertIn(".saltar-contenido:focus", css, hoja)
