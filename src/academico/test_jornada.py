from django.test import TestCase
from django.urls import reverse

from . import models
from .test_catalogo_base import CatalogoBase


class JornadaHU05Tests(CatalogoBase, TestCase):
    def test_franjas_de_una_jornada_no_se_solapan_y_las_contiguas_si(self):
        self.client.post(
            reverse("academico:jornada_crear"),
            {"nombre": "Matutina", "hora_inicio": "07:00", "hora_fin": "13:00"},
        )
        jornada = models.Jornada.objects.get(nombre="Matutina")
        self.client.post(
            reverse("academico:franja_crear", args=[jornada.pk]),
            {"hora_inicio": "07:00", "hora_fin": "09:00"},
        )
        respuesta = self.client.post(
            reverse("academico:franja_crear", args=[jornada.pk]),
            {"hora_inicio": "08:30", "hora_fin": "10:00"},
        )
        self.assertContains(respuesta, "se solapa")
        self.assertEqual(jornada.franjas.count(), 1)
        respuesta = self.client.post(
            reverse("academico:franja_crear", args=[jornada.pk]),
            {"hora_inicio": "09:00", "hora_fin": "11:00"},
            follow=True,
        )
        self.assertContains(respuesta, "09:00")
        self.assertEqual(jornada.franjas.count(), 2)
