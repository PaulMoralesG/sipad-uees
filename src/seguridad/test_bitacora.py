from unittest.mock import patch

from django.contrib.auth.models import Group, User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from auditoria.models import Auditoria


class UsuariosHU02Tests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_user("admin.prueba", password="Clave.Segura123")
        self.admin.groups.add(Group.objects.get(name="Administrador"))
        self.client.force_login(self.admin)

    def _datos(self, **cambios):
        datos = {
            "username": "nuevo.usuario",
            "first_name": "Ana",
            "last_name": "Paz",
            "email": "ana.paz@uees.edu.ec",
            "password": "Clave.Segura123",
            "password2": "Clave.Segura123",
            "is_active": "on",
        }
        datos.update(cambios)
        return datos

    def test_crea_edita_y_desactiva(self):
        inicio = timezone.now()
        respuesta = self.client.post(reverse("usuario_crear"), self._datos(), follow=True)
        self.assertContains(respuesta, "nuevo.usuario")
        usuario = User.objects.get(username="nuevo.usuario")
        self.assertTrue(usuario.is_active)
        respuesta = self.client.post(
            reverse("usuario_editar", args=[usuario.pk]),
            self._datos(first_name="Anita", password="", password2=""),
            follow=True,
        )
        self.assertContains(respuesta, "Anita")
        usuario.refresh_from_db()
        self.assertEqual(usuario.first_name, "Anita")
        self.assertTrue(usuario.check_password("Clave.Segura123"))
        respuesta = self.client.post(reverse("usuario_desactivar", args=[usuario.pk]), follow=True)
        self.assertContains(respuesta, "desactivado")
        usuario.refresh_from_db()
        self.assertFalse(usuario.is_active)
        registros = list(Auditoria.objects.filter(entidad="usuario").order_by("pk"))
        self.assertEqual([registro.accion for registro in registros], ["CREAR", "MODIFICAR", "DESACTIVAR"])
        for registro in registros:
            self.assertEqual(registro.usuario, self.admin)
            self.assertGreaterEqual(registro.fecha_hora, inicio)
            self.assertIn(f"Registro {usuario.pk}.", registro.detalle)
            self.assertIn(usuario.username, registro.detalle)

    def test_distingue_desactivacion_edicion_inactiva_y_reactivacion(self):
        usuario = User.objects.create_user("nuevo.usuario")
        url = reverse("usuario_editar", args=[usuario.pk])
        for cambios, estado, accion, detalle in (
            ({"is_active": ""}, False, "DESACTIVAR", "Desactivado"),
            ({"is_active": "", "first_name": "Anita"}, False, "MODIFICAR", "Actualizado"),
            ({"is_active": "on", "first_name": "Anita"}, True, "MODIFICAR", "Reactivado"),
        ):
            with self.subTest(detalle=detalle):
                respuesta = self.client.post(url, self._datos(password="", password2="", **cambios))
                self.assertRedirects(respuesta, reverse("usuarios"))
                usuario.refresh_from_db()
                self.assertEqual(usuario.is_active, estado)
                registro = Auditoria.objects.latest("pk")
                self.assertEqual(registro.accion, accion)
                self.assertIn(f"{detalle} usuario {usuario.username}", registro.detalle)
        self.assertEqual(Auditoria.objects.count(), 3)

    def test_desactivar_dos_veces_solo_registra_la_transicion(self):
        usuario = User.objects.create_user("nuevo.usuario")
        url = reverse("usuario_desactivar", args=[usuario.pk])
        for _ in range(2):
            self.assertRedirects(self.client.post(url), reverse("usuarios"))
        usuario.refresh_from_db()
        self.assertFalse(usuario.is_active)
        self.assertEqual(Auditoria.objects.get().accion, "DESACTIVAR")

    def test_si_falla_la_bitacora_se_revierte_la_desactivacion(self):
        usuario = User.objects.create_user("nuevo.usuario")
        url = reverse("usuario_desactivar", args=[usuario.pk])
        with patch("seguridad.usuarios.registrar_auditoria", side_effect=RuntimeError("Bitácora no disponible")):
            with self.assertRaisesMessage(RuntimeError, "Bitácora no disponible"):
                self.client.post(url)
        usuario.refresh_from_db()
        self.assertTrue(usuario.is_active)
        self.assertFalse(Auditoria.objects.exists())

    def test_un_docente_no_administra_usuarios(self):
        docente = User.objects.create_user("solo.docente", password="Clave.Segura123")
        docente.groups.add(Group.objects.get(name="Docente"))
        self.client.force_login(docente)
        self.assertEqual(self.client.get(reverse("usuarios")).status_code, 403)
        self.assertEqual(self.client.post(reverse("usuario_crear"), self._datos()).status_code, 403)
