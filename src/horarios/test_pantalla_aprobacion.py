"""Pantalla de aprobar y publicar horario según el wireframe HU13 (SIPAD-127)."""
import unittest
from unittest import mock

from django.contrib.auth.models import Group, User
from django.test import TestCase
from django.urls import reverse

from seguridad.models import CarreraAsignada

from . import services
from .tests import EscenarioChoquesHU11, H


class PantallaAprobacionTests(EscenarioChoquesHU11, TestCase):
    def setUp(self):
        super().setUp()
        self.horario = self.Horario.objects.create(
            periodo=self.periodo, carrera=self.carrera_sw, version=1, estado="En revisión",
        )
        self.AsignacionHorario.objects.create(
            horario=self.horario, paralelo=self.par_sw_1, docente=self.doc_1, recurso=self.aula_1,
            dia_semana=1, hora_inicio=H(7), hora_fin=H(9),
        )
        self.director = self.usuario("director_127", "Director de carrera")
        for carrera in (self.carrera_sw, self.carrera_cd):
            CarreraAsignada.objects.create(usuario=self.director, carrera=carrera)
        self.coordinador = self.usuario("coord_127", "Coordinador académico")
        self.client.force_login(self.director)
        self.detalle = reverse("horarios:aprobacion_detalle", args=[self.horario.pk])

    def usuario(self, nombre, rol):
        usuario = User.objects.create_user(username=nombre, password="Password123!")
        usuario.groups.add(Group.objects.get(name=rol))
        return usuario

    def accion(self, clave, datos=None, usuario=None):
        if usuario:
            self.client.force_login(usuario)
        return self.client.post(
            reverse("horarios:aprobacion_accion", args=[self.horario.pk, clave]), datos or {}, follow=True,
        )

    def en_estado(self, estado):
        self.horario.estado = estado
        self.horario.save()

    def test_la_lista_muestra_solo_horarios_por_atender(self):
        self.Horario.objects.create(periodo=self.periodo, carrera=self.carrera_cd, version=1, estado="Borrador")
        self.Horario.objects.create(periodo=self.periodo, carrera=self.carrera_cd, version=2, estado="Aprobado")

        respuesta = self.client.get(reverse("horarios:aprobacion_lista"))

        self.assertContains(respuesta, "Horarios por aprobar")
        self.assertContains(respuesta, "Software")
        self.assertContains(respuesta, "Ciencia de Datos", count=2)
        self.assertEqual({h.estado for h in respuesta.context["horarios"]}, {"En revisión", "Aprobado"})

    def test_la_lista_vacia_avisa(self):
        self.en_estado("Borrador")
        self.assertContains(self.client.get(reverse("horarios:aprobacion_lista")), "No hay horarios esperando")

    def test_el_detalle_muestra_estado_calendario_y_quien_lo_envio(self):
        self.client.force_login(self.coordinador)
        self.en_estado("Borrador")
        self.client.post(reverse("horarios:enviar_revision", args=[self.horario.pk]))

        respuesta = self.client.get(self.detalle)

        self.assertContains(respuesta, "Estado: En revisión")
        self.assertContains(respuesta, "Software · 2027-1 · Versión 1 · 1 paralelo")
        self.assertContains(respuesta, "Algoritmos (P01) · A-101")
        self.assertContains(respuesta, "Enviado a revisión por <strong>coord_127</strong>")
        self.assertContains(respuesta, "Sin choques de docente, aula ni paralelo.")

    def test_el_detalle_marca_los_choques(self):
        self.AsignacionHorario.objects.create(
            horario=self.horario, paralelo=self.par_sw_2, docente=self.doc_2, recurso=self.aula_1,
            dia_semana=1, hora_inicio=H(7), hora_fin=H(9),
        )
        respuesta = self.client.get(self.detalle)
        self.assertContains(respuesta, "Hay 1 choque en este horario.")
        self.assertContains(respuesta, "¡Choque!")

    def test_el_director_ve_aprobar_y_rechazar_en_revision(self):
        respuesta = self.client.get(self.detalle)
        self.assertEqual([a["clave"] for a in respuesta.context["acciones"]], ["aprobar", "rechazar"])
        self.assertContains(respuesta, "Confirmar rechazo")

    def test_botones_segun_rol_y_estado(self):
        casos = [
            ("Borrador", self.coordinador, ["enviar"]),
            ("Borrador", self.director, []),
            ("En revisión", self.coordinador, []),
            ("Aprobado", self.coordinador, ["publicar"]),
            ("Aprobado", self.director, []),
            ("Publicado", self.coordinador, ["nueva_version"]),
            ("Rechazado", self.coordinador, []),
            ("Publicado", self.director, []),
        ]
        for estado, usuario, esperadas in casos:
            with self.subTest(estado=estado, rol=usuario.username):
                self.en_estado(estado)
                self.client.force_login(usuario)
                respuesta = self.client.get(self.detalle)
                self.assertEqual([a["clave"] for a in respuesta.context["acciones"]], esperadas)
                if not esperadas:
                    self.assertNotContains(respuesta, "data-confirmar=")
                    self.assertContains(respuesta, respuesta.context["sin_acciones"])

    def test_rechazar_sin_observacion_muestra_el_error_y_no_llama_al_servicio(self):
        servicio = mock.Mock()
        with mock.patch.object(services, "rechazar_horario_servicio", servicio, create=True):
            respuesta = self.accion("rechazar", {"observacion": "   "})

        self.assertContains(respuesta, "La observación es obligatoria para rechazar el horario.")
        self.assertContains(respuesta, 'aria-invalid="true"')
        servicio.assert_not_called()
        self.horario.refresh_from_db()
        self.assertEqual(self.horario.estado, "En revisión")

    def test_rechazar_con_observacion_llama_al_servicio(self):
        servicio = mock.Mock(return_value={"rechazado": True, "motivo": "Horario rechazado."})
        with mock.patch.object(services, "rechazar_horario_servicio", servicio, create=True):
            respuesta = self.accion("rechazar", {"observacion": " Corregir el lunes "})

        servicio.assert_called_once_with(horario_id=self.horario.pk, usuario=self.director, observacion="Corregir el lunes")
        self.assertContains(respuesta, "Horario rechazado.")

    def test_aprobar_publicar_y_nueva_version_usan_su_servicio(self):
        casos = [
            ("aprobar", "aprobar_horario_servicio", "En revisión", self.director),
            ("publicar", "publicar_horario_servicio", "Aprobado", self.coordinador),
            ("nueva_version", "crear_nueva_version_servicio", "Publicado", self.coordinador),
        ]
        for clave, nombre, estado, usuario in casos:
            with self.subTest(clave=clave):
                self.en_estado(estado)
                servicio = mock.Mock(return_value={"ok": True, "motivo": "Hecho."})
                with mock.patch.object(services, nombre, servicio, create=True):
                    respuesta = self.accion(clave, usuario=usuario)
                servicio.assert_called_once_with(horario_id=self.horario.pk, usuario=usuario)
                self.assertContains(respuesta, "Hecho.")

    def test_si_el_servicio_dice_que_no_se_muestra_su_motivo(self):
        servicio = mock.Mock(return_value={"ok": False, "motivo": "No se puede aprobar."})
        with mock.patch.object(services, "aprobar_horario_servicio", servicio, create=True):
            self.assertContains(self.accion("aprobar"), "No se puede aprobar.")

    @unittest.skipIf(hasattr(services, "aprobar_horario_servicio"), "Con SIPAD-126 integrado hay flujo real")
    def test_sin_el_servicio_de_sipad_126_no_cambia_el_estado(self):
        respuesta = self.accion("aprobar")
        self.assertContains(respuesta, "SIPAD-126")
        self.horario.refresh_from_db()
        self.assertEqual(self.horario.estado, "En revisión")

    def test_enviar_a_revision_usa_el_servicio_existente(self):
        self.en_estado("Borrador")
        respuesta = self.accion("enviar", usuario=self.coordinador)
        self.assertContains(respuesta, "enviado a aprobación")
        self.horario.refresh_from_db()
        self.assertEqual(self.horario.estado, "En revisión")

    def test_una_accion_de_otro_rol_se_rechaza(self):
        servicio = mock.Mock()
        with mock.patch.object(services, "publicar_horario_servicio", servicio, create=True):
            self.en_estado("Aprobado")
            respuesta = self.accion("publicar", usuario=self.director)
        self.assertContains(respuesta, "no está permitida")
        servicio.assert_not_called()

    def test_otros_roles_y_anonimos_no_entran(self):
        self.client.force_login(self.usuario("docente_127", "Docente"))
        self.assertEqual(self.client.get(self.detalle).status_code, 403)
        self.assertEqual(self.client.get(reverse("horarios:aprobacion_lista")).status_code, 403)
        self.client.logout()
        self.assertIn("/login/", self.client.get(self.detalle).url)

    def test_las_versiones_se_listan_con_enlace(self):
        nueva = self.Horario.objects.create(periodo=self.periodo, carrera=self.carrera_sw, version=2, estado="Borrador")
        respuesta = self.client.get(self.detalle)
        self.assertContains(respuesta, "Versión 1 · En revisión (esta)")
        self.assertContains(respuesta, reverse("horarios:aprobacion_detalle", args=[nueva.pk]))

    def test_el_rechazado_muestra_la_observacion(self):
        self.en_estado("Rechazado")
        self.horario.observacion = "Falta el aula del viernes"
        self.horario.save()
        self.assertContains(self.client.get(self.detalle), "Falta el aula del viernes")
