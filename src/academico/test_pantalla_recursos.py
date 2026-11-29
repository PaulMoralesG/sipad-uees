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
        self.assertContains(respuesta, 'role="region" aria-label="Tabla de aulas y laboratorios" tabindex="0"')
        self.assertContains(respuesta, 'for="filtro-campus"')
        self.assertContains(respuesta, ">Filtrar</button>")
        por_campus = self.client.get(url, {"campus": self.campus_b.pk})
        self.assertContains(por_campus, "L-201")
        self.assertNotContains(por_campus, "A-101")
        por_codigo = self.client.get(url, {"campus": self.campus_a.pk, "q": "a-1"})
        self.assertContains(por_codigo, "A-101")
        self.assertNotContains(por_codigo, "L-201")

    def test_tipos_de_uso_tienen_nombre_de_grupo_y_error_asociado(self):
        respuesta = self.client.post(
            reverse("academico:recurso_crear"),
            {"campus": self.campus_a.pk, "codigo": "SIN-TIPOS", "capacidad": 20},
        )
        self.assertContains(respuesta, '<fieldset aria-describedby="id_tipos_uso_error">')
        self.assertContains(respuesta, '<legend class="form-label fs-6">Tipos de uso (puedes elegir varios) *</legend>')
        self.assertContains(respuesta, 'id="id_tipos_uso_error"')
        self.assertFalse(models.Recurso.objects.filter(codigo="SIN-TIPOS").exists())

    def test_codigo_repetido_en_el_mismo_campus(self):
        self.crear(self.campus_a, "A-101")
        teoria = models.TipoUso.objects.get(nombre="Teoría")
        datos = {"campus": self.campus_a.pk, "codigo": "a-101", "capacidad": 20, "tipos_uso": [teoria.pk]}
        respuesta = self.client.post(reverse("academico:recurso_crear"), datos)
        self.assertContains(respuesta, "Ya existe un recurso con ese código en este campus.")
        datos["campus"] = self.campus_b.pk
        self.assertEqual(self.client.post(reverse("academico:recurso_crear"), datos).status_code, 302)
        self.assertEqual(models.Recurso.objects.count(), 2)
