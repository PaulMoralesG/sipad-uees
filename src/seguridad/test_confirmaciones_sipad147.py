"""Confirmación con el diálogo propio en las acciones que cambian datos o estados (SIPAD-147)."""
from django.contrib.auth.models import Group, User
from django.template.loader import render_to_string
from django.test import TestCase
from django.urls import reverse

from academico.models import Curso, PlanEstudio, PlanEstudioCurso
from auditoria.models import Auditoria
from horarios.models import ReglaAsignacion
from horarios.tests import EscenarioChoquesHU11


class ConfirmacionesSIPAD147Tests(EscenarioChoquesHU11, TestCase):
    def setUp(self):
        super().setUp()
        self.coordinador = User.objects.create_user(username="coord_147", password="Password123!")
        self.coordinador.groups.add(Group.objects.get(name="Coordinador académico"))
        self.client.force_login(self.coordinador)

    def test_quitar_un_curso_en_el_detalle_del_plan_pide_confirmacion_con_su_nombre(self):
        plan = PlanEstudio.objects.create(carrera=self.carrera_sw, codigo="P147", anio_vigencia=2027)
        curso = Curso.objects.create(codigo="X-147", nombre="Curso de prueba", creditos=3, horas_teoria=2)
        PlanEstudioCurso.objects.create(plan=plan, curso=curso, nivel=1)

        respuesta = self.client.get(reverse("academico:plan_detail", args=[plan.pk]))

        self.assertContains(respuesta, "data-confirmar=\"¿Quitar el curso")
        self.assertContains(respuesta, "Curso de prueba")
        self.assertContains(respuesta, 'data-confirmar-boton="Quitar"')

    def test_el_interruptor_de_reglas_confirma_al_activar_y_al_desactivar(self):
        ReglaAsignacion.objects.create(
            codigo="R147A", nombre="Regla activa 147", tipo="RESTRICCION", tipo_valor="ENTERO", valor="4", activa=True,
        )
        ReglaAsignacion.objects.create(
            codigo="R147B", nombre="Regla inactiva 147", tipo="RESTRICCION", tipo_valor="ENTERO", valor="4", activa=False,
        )

        respuesta = self.client.get(reverse("horarios:reglas_index"))

        self.assertContains(respuesta, "¿Desactivar la regla Regla activa 147?")
        self.assertContains(respuesta, 'data-confirmar-boton="Desactivar"')
        self.assertContains(respuesta, "¿Activar la regla Regla inactiva 147?")
        self.assertContains(respuesta, 'data-confirmar-estilo="primary"', count=1)

    def test_repetir_una_confirmacion_aplica_el_mismo_estado_sin_duplicar_auditoria(self):
        regla = ReglaAsignacion.objects.create(
            codigo="R147C", nombre="Regla QA 147", tipo="RESTRICCION", tipo_valor="ENTERO", valor="4", activa=True,
        )
        url = reverse("horarios:regla_toggle", args=[regla.pk])
        auditoria = Auditoria.objects.filter(entidad="regla_asignacion", usuario=self.coordinador)

        for valor, esperado, cambios in (("0", False, 1), ("1", True, 2)):
            self.client.post(url, {"activa": valor})
            self.client.post(url, {"activa": valor})
            regla.refresh_from_db()
            self.assertIs(regla.activa, esperado)
            self.assertEqual(auditoria.count(), cambios)

        self.client.post(url, {"activa": "invalida"})
        self.client.post(url)
        regla.refresh_from_db()
        self.assertTrue(regla.activa)
        self.assertEqual(auditoria.count(), 2)

    def test_enviar_a_aprobacion_y_generar_propuesta_piden_confirmacion(self):
        borrador = self.Horario.objects.create(
            periodo=self.periodo, carrera=self.carrera_sw, version=1, estado="Borrador",
        )

        calendario = self.client.get(reverse("horarios:calendario", args=[borrador.pk]))
        generar = self.client.get(reverse("horarios:generar"))

        self.assertContains(calendario, "¿Enviar a aprobación el horario de Software (versión 1)?")
        self.assertContains(calendario, 'data-confirmar-boton="Enviar"')
        self.assertContains(generar, "Se creará una nueva versión en Borrador")
        self.assertContains(generar, 'data-confirmar-boton="Generar"')

    def test_el_eliminar_de_la_lista_generica_nombra_el_registro(self):
        html = render_to_string(
            "academico/crud_lista.html",
            {"titulo": "Prueba", "encabezados": ["Nombre"], "filas": [
                {"valores": ["Elemento 147"], "eliminar_url": "/eliminar/1/", "editar_url": ""},
            ], "vacio": "Sin datos"},
        )

        self.assertIn("¿Eliminar el registro Elemento 147?", html)
        self.assertIn('data-confirmar-boton="Eliminar"', html)

    def test_el_script_admite_confirmaciones_que_no_son_destructivas(self):
        from django.contrib.staticfiles import finders

        ruta = finders.find("js/sipad.js")
        with open(ruta, encoding="utf-8") as archivo:
            script = archivo.read()

        self.assertIn("data-confirmar-estilo", script)
        self.assertIn('classList.toggle("btn-primary", primario)', script)
