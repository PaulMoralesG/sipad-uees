"""Pantalla de propuesta de horario (SIPAD-119)."""
import datetime

from django.contrib.auth.models import Group, User
from django.test import TestCase
from django.urls import reverse

from academico.models import Carrera, Facultad, Institucion, PeriodoAcademico
from horarios.models import Horario


class PantallaPropuestaTests(TestCase):
    def setUp(self):
        usuario = User.objects.create_user("coord.horarios")
        usuario.groups.add(Group.objects.get(name="Coordinador académico"))
        self.client.force_login(usuario)

    def test_formulario_migas_y_versiones(self):
        respuesta = self.client.get(reverse("horarios:index"))
        self.assertContains(respuesta, "Propuesta de horario")
        self.assertContains(respuesta, 'class="migas"')
        self.assertContains(respuesta, "Generar propuesta")
        self.assertContains(respuesta, "Todavía no hay versiones de horario.")
        self.assertNotContains(respuesta, "Estado: Borrador")

    def test_sin_demanda_avisa_y_muestra_porcentaje(self):
        institucion = Institucion.objects.create(nombre="UEES")
        facultad = Facultad.objects.create(institucion=institucion, codigo="FING", nombre="Ingeniería")
        carrera = Carrera.objects.create(facultad=facultad, codigo="ISW", nombre="Software")
        periodo = PeriodoAcademico.objects.create(
            codigo="2027-1", fecha_inicio=datetime.date(2027, 4, 1), fecha_fin=datetime.date(2027, 8, 1),
        )
        respuesta = self.client.post(
            reverse("horarios:generar"), {"periodo": periodo.pk, "carrera": carrera.pk}, follow=True
        )
        horario = Horario.objects.get()
        consulta = f"{reverse('horarios:index')}?horario_id={horario.pk}"
        self.assertEqual(respuesta.redirect_chain, [(consulta, 302)])
        self.assertContains(respuesta, "No hay paralelos demandados")
        self.assertContains(respuesta, 'role="progressbar"')
        self.assertContains(respuesta, "Estado: Borrador")
        html = respuesta.content.decode()
        self.assertLess(html.index("</h1>"), html.index("Estado: Borrador"))
        self.assertLess(html.index("Estado: Borrador"), html.index("<form method=\"post\" class=\"row"))
        self.assertContains(self.client.get(consulta), "No hay paralelos demandados")
        self.assertEqual(Horario.objects.count(), 1)

    def test_menu_muestra_horarios(self):
        etiquetas = [o["etiqueta"] for o in self.client.get(reverse("inicio")).context["menu_opciones"]]
        self.assertIn("Horarios", etiquetas)
