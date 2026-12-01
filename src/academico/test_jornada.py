from concurrent.futures import ThreadPoolExecutor
from datetime import time
from threading import Barrier

from django.contrib.auth.models import Group, User
from django.db import connections
from django.test import Client, TestCase, TransactionTestCase, skipUnlessDBFeature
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


class FranjasConcurrentesTests(TransactionTestCase):
    @skipUnlessDBFeature("has_select_for_update")
    def test_altas_solapadas_simultaneas_solo_guardan_una_franja(self):
        jornada = models.Jornada.objects.create(nombre="Matutina", hora_inicio=time(7), hora_fin=time(13))
        usuario = User.objects.create_user(username="coordinacion_qa")
        usuario.groups.add(Group.objects.get(name="Coordinador académico"))
        url = reverse("academico:franja_crear", args=[jornada.pk])
        empezar = Barrier(2)

        def guardar(inicio, fin):
            try:
                cliente = Client()
                cliente.force_login(usuario)
                empezar.wait(timeout=10)
                return cliente.post(url, {"hora_inicio": inicio, "hora_fin": fin})
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=2) as executor:
            solicitudes = [executor.submit(guardar, inicio, fin)
                            for inicio, fin in (("07:00", "09:00"), ("08:00", "10:00"))]
            respuestas = [solicitud.result(timeout=20) for solicitud in solicitudes]

        self.assertEqual(sorted(respuesta.status_code for respuesta in respuestas), [200, 302])
        rechazada = next(respuesta for respuesta in respuestas if respuesta.status_code == 200)
        self.assertContains(rechazada, "se solapa")
        self.assertEqual(jornada.franjas.count(), 1)
