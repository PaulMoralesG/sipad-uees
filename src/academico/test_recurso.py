from django.test import TestCase
from django.urls import reverse

from . import models
from .test_catalogo_base import CatalogoBase


class RecursoHU08Tests(CatalogoBase, TestCase):
    def test_aula_exige_capacidad_mayor_que_cero_y_varios_tipos(self):
        teoria = models.TipoUso.objects.get(nombre="Teoría")
        laboratorio = models.TipoUso.objects.get(nombre="Laboratorio de cómputo")
        respuesta = self.client.post(
            reverse("academico:recurso_crear"),
            {
                "campus": self.campus_a.pk,
                "codigo": "A-0",
                "capacidad": 0,
                "tipos_uso": [teoria.pk],
            },
        )
        self.assertContains(respuesta, "mayor que cero")
        self.assertFalse(models.Recurso.objects.filter(codigo="A-0").exists())
        respuesta = self.client.post(
            reverse("academico:recurso_crear"),
            {
                "campus": self.campus_a.pk,
                "codigo": "LAB-1",
                "capacidad": 30,
                "tipos_uso": [teoria.pk, laboratorio.pk],
            },
            follow=True,
        )
        self.assertContains(respuesta, "LAB-1")
        recurso = models.Recurso.objects.get(codigo="LAB-1")
        self.assertEqual(recurso.capacidad, 30)
        self.assertEqual(recurso.tipos_uso.count(), 2)
