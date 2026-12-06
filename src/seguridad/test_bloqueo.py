from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from threading import Barrier

from django.contrib.auth import authenticate
from django.contrib.auth.models import Group, User
from django.db import connections
from django.test import TestCase, TransactionTestCase, override_settings, skipUnlessDBFeature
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

    def test_mismo_bloqueo_en_admin_y_en_login(self):
        self.usuario.is_staff = True
        self.usuario.save(update_fields=["is_staff"])
        datos = {"username": self.usuario.username, "password": "incorrecta"}
        for _ in range(4):
            self.client.post(reverse("login"), datos)
        self.client.post(reverse("admin:login"), datos)
        datos["password"] = self.clave
        self.assertEqual(self.client.post(reverse("admin:login"), datos).status_code, 200)
        self.assertContains(self.client.post(reverse("login"), datos), "cuenta está bloqueada")
        self.assertNotIn("_auth_user_id", self.client.session)

        BloqueoCuenta.objects.filter(usuario=self.usuario).update(
            bloqueado_hasta=timezone.now() - timedelta(seconds=1),
        )
        self.assertEqual(self.client.post(reverse("admin:login"), datos).status_code, 302)
        self.assertEqual(BloqueoCuenta.objects.get(usuario=self.usuario).intentos_fallidos, 0)


@override_settings(PASSWORD_HASHERS=["django.contrib.auth.hashers.MD5PasswordHasher"])
class BloqueoConcurrenteTests(TransactionTestCase):
    @skipUnlessDBFeature("has_select_for_update")
    def test_cinco_fallos_simultaneos_se_contabilizan(self):
        usuario = User.objects.create_user("docente.qa", password="ClaveDePrueba")
        iniciar = Barrier(5)

        def fallar():
            try:
                iniciar.wait(timeout=10)
                return authenticate(username=usuario.username, password="incorrecta")
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=5) as executor:
            resultados = [executor.submit(fallar) for _ in range(5)]
            self.assertEqual([resultado.result(timeout=20) for resultado in resultados], [None] * 5)
        bloqueo = BloqueoCuenta.objects.get(usuario=usuario)
        self.assertEqual(bloqueo.intentos_fallidos, 5)
        self.assertGreater(bloqueo.bloqueado_hasta, timezone.now())
