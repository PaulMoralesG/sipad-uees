from datetime import timedelta

from django.contrib.auth.models import Group, User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import BloqueoCuenta


class BloqueoHU01Tests(TestCase):
    def setUp(self):
        self.clave = "Clave.Segura123"
        self.usuario = User.objects.create_user(
            "docente.demo", email="docente.demo@uees.edu.ec", password=self.clave
        )
        self.usuario.groups.add(Group.objects.get(name="Docente"))

    def test_usuario_activo_entra_al_panel_de_su_rol(self):
        respuesta = self.client.post(
            reverse("login"),
            {"username": "docente.demo", "password": self.clave},
            follow=True,
        )
        self.assertContains(respuesta, "Docente")
        self.assertContains(respuesta, "Bienvenido")

    def test_usuario_inactivo_no_entra(self):
        self.usuario.is_active = False
        self.usuario.save(update_fields=["is_active"])
        respuesta = self.client.post(
            reverse("login"),
            {"username": "docente.demo", "password": self.clave},
        )
        self.assertEqual(respuesta.status_code, 200)
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_cinco_fallos_bloquean_quince_minutos(self):
        for _ in range(5):
            self.client.post(reverse("login"), {"username": "docente.demo", "password": "incorrecta"})
        bloqueo = BloqueoCuenta.objects.get(usuario=self.usuario)
        self.assertEqual(bloqueo.intentos_fallidos, 5)
        self.assertGreaterEqual(bloqueo.bloqueado_hasta, timezone.now() + timedelta(minutes=14))
        self.assertLessEqual(bloqueo.bloqueado_hasta, timezone.now() + timedelta(minutes=16))
        respuesta = self.client.post(
            reverse("login"),
            {"username": "docente.demo", "password": self.clave},
        )
        self.assertContains(respuesta, "bloqueada")
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_un_ingreso_correcto_reinicia_los_intentos(self):
        self.client.post(reverse("login"), {"username": "docente.demo", "password": "incorrecta"})
        self.client.post(reverse("login"), {"username": "docente.demo", "password": self.clave})
        bloqueo = BloqueoCuenta.objects.get(usuario=self.usuario)
        self.assertEqual(bloqueo.intentos_fallidos, 0)
        self.assertIsNone(bloqueo.bloqueado_hasta)
