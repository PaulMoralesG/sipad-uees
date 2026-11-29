"""Pantalla de usuarios segun el wireframe HU02 (SIPAD-134)."""
from django.contrib.auth.models import Group, User
from django.test import TestCase
from django.urls import reverse


class PantallaUsuariosTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_user("admin.pantalla")
        self.admin.groups.add(Group.objects.get(name="Administrador"))
        self.otro = User.objects.create_user("jperez", first_name="Juan", last_name="Pérez")
        self.client.force_login(self.admin)

    def test_busca_por_nombre_completo(self):
        respuesta = self.client.get(reverse("usuarios"), {"q": "Juan Pérez"})
        self.assertEqual(list(respuesta.context["usuarios"]), [self.otro])

    def test_desactivar_pide_confirmacion_y_no_se_ofrece_a_la_propia_cuenta(self):
        respuesta = self.client.get(reverse("usuarios"))
        self.assertContains(respuesta, "return confirm(", count=1)
        self.assertNotContains(respuesta, reverse("usuario_desactivar", args=[self.admin.pk]))

    def test_edicion_explica_la_contrasena(self):
        respuesta = self.client.get(reverse("usuario_editar", args=[self.otro.pk]))
        self.assertContains(respuesta, "Déjala en blanco")
