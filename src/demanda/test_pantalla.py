"""Pantalla de demanda academica con el diseño comun (SIPAD-98)."""
from django.contrib.auth.models import Group, User
from django.test import TestCase
from django.urls import reverse


class PantallaDemandaTests(TestCase):
    def usuario(self, rol):
        usuario = User.objects.create_user(f"usuario-{rol}")
        usuario.groups.add(Group.objects.get_or_create(name=rol)[0])
        self.client.force_login(usuario)
        return usuario

    def test_lista_con_migas_filtros_etiquetados_y_tabla_accesible(self):
        self.usuario("Coordinador académico")
        respuesta = self.client.get(reverse("demanda:index"))
        self.assertContains(respuesta, 'class="migas"')
        for filtro in ("periodo", "carrera", "jornada", "campus"):
            self.assertContains(respuesta, f'<label for="filtro-{filtro}"')
        self.assertContains(respuesta, 'role="region" aria-label="Tabla de demanda y paralelos" tabindex="0"')

    def test_formulario_con_cancelar_y_guardar(self):
        self.usuario("Coordinador académico")
        respuesta = self.client.get(reverse("demanda:demanda_crear"))
        self.assertContains(respuesta, "Cancelar")
        self.assertContains(respuesta, "Guardar")

    def test_menu_muestra_demanda_segun_rol(self):
        self.usuario("Director de carrera")
        etiquetas = [o["etiqueta"] for o in self.client.get(reverse("inicio")).context["menu_opciones"]]
        self.assertIn("Demanda", etiquetas)
        self.client.logout()
        self.usuario("Docente")
        etiquetas = [o["etiqueta"] for o in self.client.get(reverse("inicio")).context["menu_opciones"]]
        self.assertNotIn("Demanda", etiquetas)
