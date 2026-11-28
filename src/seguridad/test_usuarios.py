from django.contrib.auth.models import Group, User
from django.test import TestCase
from django.urls import reverse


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

    def test_un_docente_no_administra_usuarios(self):
        docente = User.objects.create_user("solo.docente", password="Clave.Segura123")
        docente.groups.add(Group.objects.get(name="Docente"))
        self.client.force_login(docente)
        self.assertEqual(self.client.get(reverse("usuarios")).status_code, 403)
        self.assertEqual(self.client.post(reverse("usuario_crear"), self._datos()).status_code, 403)

    def test_editar_propia_cuenta_conserva_acceso(self):
        self.client.post(
            reverse("usuario_editar", args=[self.admin.pk]),
            self._datos(username=self.admin.username, first_name="Ana", password="", password2="", is_active=""),
        )
        self.admin.refresh_from_db()
        self.assertTrue(self.admin.is_active)
        self.assertEqual(self.admin.first_name, "Ana")
