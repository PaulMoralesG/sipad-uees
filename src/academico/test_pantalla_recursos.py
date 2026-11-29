"""Pantalla de aulas y laboratorios segun el wireframe HU08 (SIPAD-96)."""
from django.test import TestCase
from django.urls import reverse

from . import models
from .test_catalogo_base import CatalogoBase


class PantallaRecursosTests(CatalogoBase, TestCase):
    def crear(self, campus, codigo):
        return models.Recurso.objects.create(campus=campus, codigo=codigo, capacidad=30)

    def test_columnas_y_filtros(self):
        self.crear(self.campus_a, "A-101")
        self.crear(self.campus_b, "L-201")
        url = reverse("academico:recurso_lista")
        respuesta = self.client.get(url)
        for columna in ("Código", "Campus", "Capacidad", "Tipos de uso"):
            self.assertContains(respuesta, f"<th>{columna}</th>", html=True)
        por_campus = self.client.get(url, {"campus": self.campus_b.pk})
        self.assertContains(por_campus, "L-201")
        self.assertNotContains(por_campus, "A-101")
        por_codigo = self.client.get(url, {"q": "a-1"})
        self.assertContains(por_codigo, "A-101")
        self.assertNotContains(por_codigo, "L-201")

    def test_codigo_repetido_en_el_mismo_campus(self):
        self.crear(self.campus_a, "A-101")
        teoria = models.TipoUso.objects.get(nombre="Teoría")
        datos = {"campus": self.campus_a.pk, "codigo": "a-101", "capacidad": 20, "tipos_uso": [teoria.pk]}
        respuesta = self.client.post(reverse("academico:recurso_crear"), datos)
        self.assertContains(respuesta, "Ya existe un recurso con ese código en este campus.")
        datos["campus"] = self.campus_b.pk
        self.assertEqual(self.client.post(reverse("academico:recurso_crear"), datos).status_code, 302)
        self.assertEqual(models.Recurso.objects.count(), 2)

    def test_registrar_abre_una_ventana_sobre_la_lista(self):
        self.crear(self.campus_a, "A-101")
        respuesta = self.client.get(reverse("academico:recurso_crear"))
        self.assertContains(respuesta, '<dialog id="modal-recurso"')
        self.assertContains(respuesta, "Registrar recurso")
        self.assertContains(respuesta, "Selecciona...")
        self.assertContains(respuesta, "A-101")
        ventana = respuesta.content.decode().split("<dialog", 1)[1]
        self.assertLess(ventana.index('name="codigo"'), ventana.index('name="campus"'))

    def test_editar_precarga_los_datos_en_la_ventana(self):
        recurso = self.crear(self.campus_a, "A-101")
        respuesta = self.client.get(reverse("academico:recurso_editar", args=[recurso.pk]))
        self.assertContains(respuesta, "Editar recurso A-101")
        self.assertContains(respuesta, 'value="A-101"')
        self.assertContains(respuesta, f'data-cerrar="{reverse("academico:recurso_lista")}"')

    def test_la_lista_sola_no_abre_la_ventana(self):
        self.assertNotContains(self.client.get(reverse("academico:recurso_lista")), "<dialog")
