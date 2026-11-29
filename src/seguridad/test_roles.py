from django.contrib.auth.models import Group, User
from django.test import TestCase
from django.urls import reverse

from auditoria.models import Auditoria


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
        auditoria = Auditoria.objects.get(entidad="usuario", accion="MODIFICAR")
        self.assertEqual(auditoria.usuario, admin)
        self.assertIn("Coordinador académico, Docente", auditoria.detalle)

        self.client.force_login(usuario)
        self.assertEqual(self.client.get(reverse("academico:estructura_index")).status_code, 200)
        self.assertEqual(self.client.get(reverse("usuarios")).status_code, 403)

        docente = User.objects.create_user("solo.docente", password="Clave.Segura123")
        docente.groups.add(Group.objects.get(name="Docente"))
        self.client.force_login(docente)
        self.assertEqual(self.client.get(reverse("asignar_roles", args=[usuario.pk])).status_code, 403)

    def test_seleccion_invalida_no_altera_los_roles_ni_la_bitacora(self):
        admin = User.objects.create_user("admin.roles")
        admin.groups.add(Group.objects.get(name="Administrador"))
        usuario = User.objects.create_user("docente.roles")
        docente = Group.objects.get(name="Docente")
        usuario.groups.add(docente)
        self.client.force_login(admin)
        url = reverse("asignar_roles", args=[usuario.pk])

        for valor in ("invalido", Group.objects.latest("pk").pk + 1):
            with self.subTest(valor=valor):
                respuesta = self.client.post(url, {"grupos": [valor]})
                self.assertContains(respuesta, 'aria-describedby="id_grupos_error"')
                self.assertEqual(list(usuario.groups.all()), [docente])
        self.assertFalse(Auditoria.objects.exists())

        self.assertRedirects(self.client.post(url), url)
        self.assertFalse(usuario.groups.exists())
        self.assertIn("Antes: Docente", Auditoria.objects.get().detalle)

    def test_administrador_conserva_su_propio_acceso(self):
        admin = User.objects.create_user("admin.propio")
        grupo = Group.objects.get(name="Administrador")
        admin.groups.add(grupo)
        self.client.force_login(admin)
        respuesta = self.client.post(reverse("asignar_roles", args=[admin.pk]))
        self.assertContains(respuesta, "Debes conservar el rol Administrador")
        self.assertEqual(list(admin.groups.all()), [grupo])
        self.assertEqual(self.client.get(reverse("usuarios")).status_code, 200)
        self.assertFalse(Auditoria.objects.exists())
