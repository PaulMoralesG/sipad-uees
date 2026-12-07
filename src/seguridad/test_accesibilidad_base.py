"""Accesibilidad base de las pantallas (SIPAD-148)."""
import re

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from academico.models import Institucion, Facultad


class AccesibilidadBaseTests(TestCase):
    PANTALLAS = (
        "inicio", "academico:estructura_index", "academico:oferta_index", "academico:recurso_lista",
        "academico:periodo_lista", "academico:docente_lista", "demanda:index",
        "usuarios", "horarios:reglas_index", "horarios:index", "horarios:mi_horario",
    )

    def setUp(self):
        self.admin = User.objects.create_superuser(username="admin_148", password="Password123!")
        institucion = Institucion.objects.create(nombre="UEES")
        Facultad.objects.create(institucion=institucion, codigo="FING", nombre="Ingeniería")
        self.client.force_login(self.admin)

    def pagina(self, nombre):
        respuesta = self.client.get(reverse(nombre))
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

    def test_el_titulo_de_crear_y_editar_no_se_repite(self):
        crear = self.client.get(reverse("academico:jornada_crear")).content.decode()
        listado = self.pagina("academico:periodo_lista")

        titulo_crear = re.search(r"<title>(.*?)</title>", crear, re.S).group(1)
        titulo_lista = re.search(r"<title>(.*?)</title>", listado, re.S).group(1)

        self.assertNotEqual(titulo_crear, titulo_lista)
        self.assertIn("Período y jornadas", titulo_crear)

    def test_el_foco_visible_esta_definido_en_las_hojas_de_estilo(self):
        from django.contrib.staticfiles import finders

        for hoja in ("css/sipad.css", "css/login.css"):
            with open(finders.find(hoja), encoding="utf-8") as archivo:
                css = archivo.read()
            self.assertIn("a:focus-visible", css, hoja)
            self.assertIn(".saltar-contenido:focus", css, hoja)
