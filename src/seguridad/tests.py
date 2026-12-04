from django.contrib.auth.models import Group, User
from django.test import TestCase
from django.urls import reverse


class SeguridadTests(TestCase):
    def test_roles_creados(self):
        self.assertEqual(Group.objects.filter(name="Coordinador académico").count(), 1)
        self.assertEqual(Group.objects.count(), 6)

    def test_inicio_requiere_login(self):
        r = self.client.get(reverse("inicio"))
        self.assertEqual(r.status_code, 302)
        self.assertIn(reverse("login"), r.url)

    def test_login_correcto_muestra_inicio(self):
        coordinador = User.objects.create_user("coordinador", password="Clave.Segura123")
        coordinador.groups.add(Group.objects.get(name="Coordinador académico"))
        login = reverse("login")
        self.assertContains(self.client.get(login), 'type="text" name="username"')
        r = self.client.post(login, {"username": "coordinador", "password": "Clave.Segura123"}, follow=True)
        self.assertContains(r, "Datos académicos")
