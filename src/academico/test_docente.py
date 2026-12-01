from django.test import TestCase
from django.urls import reverse

from . import models
from .test_catalogo_base import CatalogoBase


class DocenteHU06Tests(CatalogoBase, TestCase):
    def _datos(self):
        return {
            "departamento": self.departamento.pk,
            "cedula": "0912345678",
            "nombres": "María Torres",
            "email": "mtorres@uees.edu.ec",
            "tipo_contrato": "Tiempo completo",
            "carga_maxima": 20,
            "campus": [self.campus_a.pk],
            "cursos": [self.curso_a.pk],
            "periodo_valor": self.periodo.pk,
            "valor_hora": "25.50",
        }

    def test_la_cedula_es_unica_y_guarda_el_valor_hora(self):
        respuesta = self.client.post(reverse("academico:docente_crear"), self._datos(), follow=True)
        self.assertContains(respuesta, "María Torres")
        docente = models.Docente.objects.get(cedula="0912345678")
        self.assertEqual(str(docente.valores_hora.get().valor_hora), "25.50")
        datos = self._datos()
        datos["email"] = "otro@uees.edu.ec"
        respuesta = self.client.post(reverse("academico:docente_crear"), datos)
        self.assertContains(respuesta, "Ya existe un docente con esa cédula")
        self.assertEqual(models.Docente.objects.filter(cedula="0912345678").count(), 1)
