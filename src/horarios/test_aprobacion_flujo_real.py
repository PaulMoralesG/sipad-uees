"""La pantalla de aprobar y publicar con el flujo de estados real (SIPAD-127 con SIPAD-126).

Estas pruebas se omiten mientras los servicios de SIPAD-126 no estén en la rama.
"""
import unittest

from django.contrib.auth.models import Group, User
from django.test import TestCase
from django.urls import reverse

from auditoria.models import Auditoria
from seguridad.models import CarreraAsignada

from . import services
from .tests import EscenarioChoquesHU11, H

HAY_FLUJO = hasattr(services, "aprobar_horario_servicio")


@unittest.skipUnless(HAY_FLUJO, "Falta el flujo de estados de SIPAD-126")
class PantallaAprobacionConFlujoRealTests(EscenarioChoquesHU11, TestCase):
    def setUp(self):
        super().setUp()
        self.horario = self.Horario.objects.create(
            periodo=self.periodo, carrera=self.carrera_sw, version=1, estado="En revisión",
        )
        # Una clase por cada paralelo de Software, para que el horario no tenga pendientes ni choques.
        self.AsignacionHorario.objects.create(
            horario=self.horario, paralelo=self.par_sw_1, docente=self.doc_1, recurso=self.aula_1,
            dia_semana=1, hora_inicio=H(7), hora_fin=H(9),
        )
        self.AsignacionHorario.objects.create(
            horario=self.horario, paralelo=self.par_sw_2, docente=self.doc_2, recurso=self.aula_2,
            dia_semana=2, hora_inicio=H(7), hora_fin=H(9),
        )
        self.director = self.usuario("director_real", "Director de carrera")
        CarreraAsignada.objects.create(usuario=self.director, carrera=self.carrera_sw)
        self.coordinador = self.usuario("coord_real", "Coordinador académico")

    def usuario(self, nombre, rol):
        usuario = User.objects.create_user(username=nombre, password="Password123!")
        usuario.groups.add(Group.objects.get(name=rol))
        return usuario

    def accion(self, usuario, clave, datos=None):
        self.client.force_login(usuario)
        return self.client.post(
            reverse("horarios:aprobacion_accion", args=[self.horario.pk, clave]), datos or {}, follow=True,
        )

    def test_recorrido_completo_aprobar_y_publicar(self):
        self.accion(self.director, "aprobar")
        self.horario.refresh_from_db()
        self.assertEqual(self.horario.estado, "Aprobado")

        self.accion(self.coordinador, "publicar")
        self.horario.refresh_from_db()
        self.assertEqual(self.horario.estado, "Publicado")
        self.assertTrue(Auditoria.objects.filter(accion="PUBLICAR").exists())

    def test_reemplazar_publicado_conserva_la_version_vigente_hasta_publicar(self):
        self.horario.version = 2
        self.horario.save(update_fields=["version"])
        anterior = self.Horario.objects.create(
            periodo=self.periodo, carrera=self.carrera_sw, version=1, estado="Publicado",
        )
        for bloque in self.horario.asignaciones.all():
            self.AsignacionHorario.objects.create(
                horario=anterior, paralelo=bloque.paralelo, docente=bloque.docente, recurso=bloque.recurso,
                dia_semana=bloque.dia_semana, hora_inicio=bloque.hora_inicio, hora_fin=bloque.hora_fin,
            )

        self.client.force_login(self.director)
        detalle = reverse("horarios:aprobacion_detalle", args=[self.horario.pk])
        respuesta = self.client.get(detalle)
        self.assertEqual(respuesta.context["total_choques"], 0)
        self.accion(self.director, "aprobar")
        self.horario.refresh_from_db()
        self.assertEqual(self.horario.estado, "Aprobado")

        self.client.force_login(self.coordinador)
        respuesta = self.client.get(detalle)
        self.assertNotContains(respuesta, "se notificará a los docentes")
        consulta = reverse("horarios:mi_horario")
        self.assertEqual(self.client.get(consulta).context["horario"].pk, anterior.pk)
        self.accion(self.coordinador, "publicar")
        self.assertEqual(self.client.get(consulta).context["horario"].pk, self.horario.pk)

    def test_rechazar_guarda_la_observacion_y_abre_un_borrador(self):
        self.accion(self.director, "rechazar", {"observacion": "Falta el aula de laboratorio."})

        self.horario.refresh_from_db()
        self.assertEqual((self.horario.estado, self.horario.observacion), ("Rechazado", "Falta el aula de laboratorio."))
        nueva = self.Horario.objects.get(carrera=self.carrera_sw, version=2)
        self.assertEqual(nueva.estado, "Borrador")
        self.assertEqual(nueva.asignaciones.count(), 2)

    def test_rechazar_sin_observacion_no_cambia_el_estado(self):
        respuesta = self.accion(self.director, "rechazar", {"observacion": "  "})

        self.assertContains(respuesta, "La observación es obligatoria")
        self.horario.refresh_from_db()
        self.assertEqual(self.horario.estado, "En revisión")

    def test_nueva_version_deja_vigente_la_publicada(self):
        self.horario.estado = "Publicado"
        self.horario.save()

        self.accion(self.coordinador, "nueva_version")

        self.horario.refresh_from_db()
        self.assertEqual(self.horario.estado, "Publicado")
        self.assertEqual(self.Horario.objects.get(carrera=self.carrera_sw, version=2).estado, "Borrador")

    def test_aprobar_con_un_paralelo_sin_asignar_muestra_el_motivo(self):
        self.horario.asignaciones.filter(paralelo=self.par_sw_2).delete()

        respuesta = self.accion(self.director, "aprobar")

        self.assertContains(respuesta, "sin asignar")
        self.horario.refresh_from_db()
        self.assertEqual(self.horario.estado, "En revisión")
