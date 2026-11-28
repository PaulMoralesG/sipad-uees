from django.test import TestCase
from django.urls import reverse

from . import models
from .test_catalogo_base import CatalogoBase


class PeriodoHU05Tests(CatalogoBase, TestCase):
    def test_rechaza_periodo_con_inicio_mayor_o_igual_que_fin(self):
        respuesta = self.client.post(
            reverse("academico:periodo_crear"),
            {
                "codigo": "2027-2",
                "fecha_inicio": "2027-12-01",
                "fecha_fin": "2027-09-01",
                "estado": "Planificación",
            },
        )
        self.assertContains(respuesta, "anterior a la fecha de fin")
        self.assertFalse(models.PeriodoAcademico.objects.filter(codigo="2027-2").exists())
