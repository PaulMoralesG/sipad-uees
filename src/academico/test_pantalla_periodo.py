"""Pantalla de período y jornadas según el wireframe HU05 (SIPAD-80)."""
from datetime import time

from django.test import TestCase
from django.urls import reverse

from . import models
from .test_catalogo_base import CatalogoBase


class PantallaPeriodoTests(CatalogoBase, TestCase):
    def jornada(self, nombre="Matutina", inicio=7, fin=13):
        return models.Jornada.objects.create(nombre=nombre, hora_inicio=time(inicio), hora_fin=time(fin))

    def franja(self, jornada, inicio, fin):
        return models.Franja.objects.create(jornada=jornada, hora_inicio=inicio, hora_fin=fin)

    def test_periodo_y_tabla_de_franjas_en_la_misma_pantalla(self):
        franja = self.franja(self.jornada(), time(7), time(8, 30))
        respuesta = self.client.get(reverse("academico:periodo_lista"))

        self.assertContains(respuesta, "Período académico")
        self.assertContains(respuesta, 'value="2027-1"')
        for columna in ("Jornada", "Franja", "Hora inicio", "Hora fin", "Acciones"):
            self.assertContains(respuesta, f'<th scope="col">{columna}</th>', html=True)
        self.assertContains(respuesta, "<td>08:30</td>", html=True)
        self.assertContains(respuesta, reverse("academico:franja_editar", args=[franja.pk]))
        self.assertContains(respuesta, "+ Nueva franja")
        self.assertNotContains(respuesta, "<dialog")

    def test_fechas_invertidas_muestran_el_error_sin_perder_el_resumen(self):
        datos = {"codigo": "2027-1", "fecha_inicio": "2027-09-01", "fecha_fin": "2027-08-01",
                 "estado": "Planificación"}
        respuesta = self.client.post(reverse("academico:periodo_editar", args=[self.periodo.pk]), datos)

        self.assertContains(respuesta, "La fecha de inicio debe ser anterior a la fecha de fin.")
        self.assertEqual(respuesta.context["periodo"].fecha_inicio, self.periodo.fecha_inicio)

    def test_selector_abre_otro_periodo(self):
        respuesta = self.client.get(reverse("academico:periodo_lista"), {"periodo": self.periodo.pk})
        self.assertRedirects(respuesta, reverse("academico:periodo_editar", args=[self.periodo.pk]))

    def test_solape_nombra_la_franja_dentro_de_la_ventana(self):
        jornada = self.jornada()
        self.franja(jornada, time(7), time(8, 30))
        respuesta = self.client.post(
            reverse("academico:franja_nueva"),
            {"jornada": jornada.pk, "hora_inicio": "08:00", "hora_fin": "09:30"},
        )

        self.assertContains(respuesta, "<dialog")
        self.assertContains(respuesta, "La franja se solapa con Matutina 1 (07:00–08:30).")
        self.assertEqual(jornada.franjas.count(), 1)

    def test_franja_fuera_de_la_jornada_se_rechaza(self):
        jornada = self.jornada()
        respuesta = self.client.post(
            reverse("academico:franja_nueva"),
            {"jornada": jornada.pk, "hora_inicio": "15:00", "hora_fin": "16:00"},
        )

        self.assertContains(respuesta, "debe estar dentro de la jornada Matutina (07:00–13:00)")
        self.assertFalse(jornada.franjas.exists())

    def test_editar_franja_y_no_dejarla_fuera_al_cambiar_la_jornada(self):
        jornada = self.jornada()
        franja = self.franja(jornada, time(7), time(9))
        editar = reverse("academico:franja_editar", args=[franja.pk])
        self.assertContains(self.client.get(editar), 'value="07:00"')
        respuesta = self.client.post(editar, {"jornada": jornada.pk, "hora_inicio": "07:30", "hora_fin": "09:00"})
        self.assertRedirects(respuesta, reverse("academico:periodo_lista"))
        franja.refresh_from_db()
        self.assertEqual(franja.hora_inicio, time(7, 30))

        respuesta = self.client.post(
            reverse("academico:jornada_editar", args=[jornada.pk]),
            {"nombre": "Matutina", "hora_inicio": "08:00", "hora_fin": "13:00"},
        )

        self.assertContains(respuesta, "Hay franjas fuera de ese horario: 07:30–09:00.")
        jornada.refresh_from_db()
        self.assertEqual(jornada.hora_inicio, time(7))

    def test_eliminar_franja_vuelve_a_la_pantalla(self):
        franja = self.franja(self.jornada(), time(7), time(9))
        respuesta = self.client.post(reverse("academico:franja_eliminar", args=[franja.pk]))
        self.assertRedirects(respuesta, reverse("academico:periodo_lista"))
        self.assertFalse(models.Franja.objects.exists())
