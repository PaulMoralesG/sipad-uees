from datetime import date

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

    def test_editar_muestra_las_fechas_guardadas_en_los_campos_nativos(self):
        periodo = models.PeriodoAcademico.objects.create(
            codigo="2027-2",
            fecha_inicio=date(2027, 4, 5),
            fecha_fin=date(2027, 8, 20),
            fecha_limite_disponibilidad=date(2027, 3, 22),
        )
        respuesta = self.client.get(reverse("academico:periodo_editar", args=[periodo.pk]))
        for fecha in ("2027-04-05", "2027-08-20", "2027-03-22"):
            self.assertContains(respuesta, f'value="{fecha}"')
