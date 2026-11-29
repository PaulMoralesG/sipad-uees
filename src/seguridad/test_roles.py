from django.contrib.auth.models import Group, User
from django.test import TestCase
from django.urls import reverse


class RolesHU02Tests(TestCase):
    def test_asigna_varios_roles_y_rechaza_a_quien_no_es_administrador(self):
        admin = User.objects.create_user("admin.prueba", password="Clave.Segura123")
        admin.groups.add(Group.objects.get(name="Administrador"))
        usuario = User.objects.create_user("ana.paz", password="Clave.Segura123")
        grupos = Group.objects.filter(name__in=["Docente", "Coordinador académico"])
        self.client.force_login(admin)
        respuesta = self.client.post(
            reverse("asignar_roles", args=[usuario.pk]),
            {"grupos": [grupo.pk for grupo in grupos]},
            follow=True,
        )
        self.assertContains(respuesta, "actualizados")
        self.assertCountEqual(
            usuario.groups.values_list("name", flat=True),
            ["Docente", "Coordinador académico"],
        )
        docente = User.objects.create_user("solo.docente", password="Clave.Segura123")
        docente.groups.add(Group.objects.get(name="Docente"))
        self.client.force_login(docente)
        self.assertEqual(self.client.get(reverse("asignar_roles", args=[usuario.pk])).status_code, 403)
