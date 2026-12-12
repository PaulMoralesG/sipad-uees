"""Pantalla de choques de horario según el wireframe HU11 (SIPAD-120)."""
from django.contrib.auth.models import Group, User
from django.test import TestCase
from django.urls import reverse

from academico.models import PlanEstudio, PlanEstudioCurso

from .tests import EscenarioChoquesHU11, H


class PantallaChoquesTests(EscenarioChoquesHU11, TestCase):
    def setUp(self):
        super().setUp()
        usuario = User.objects.create_user(username="coord_120", password="Password123!")
        usuario.groups.add(Group.objects.get(name="Coordinador académico"))
        self.client.force_login(usuario)
        self.borrador = self.Horario.objects.create(
            periodo=self.periodo, carrera=self.carrera_sw, version=1, estado="Borrador",
        )
        self.url = reverse("horarios:calendario", args=[self.borrador.pk])

    def bloque(self, paralelo, docente, aula, dia=2, inicio=7, fin=9, horario=None):
        return self.AsignacionHorario.objects.create(
            horario=horario or self.borrador, paralelo=paralelo, docente=docente,
            recurso=aula, dia_semana=dia, hora_inicio=H(inicio), hora_fin=H(fin),
        )

    def crear_choque_de_docente(self):
        self.bloque(self.par_sw_1, self.doc_1, self.aula_1)
        self.bloque(self.par_sw_2, self.doc_1, self.aula_2)

    def test_calendario_semanal_con_detalle_de_choques(self):
        self.crear_choque_de_docente()
        respuesta = self.client.get(self.url)

        self.assertTemplateUsed(respuesta, "horarios/calendario.html")
        self.assertContains(respuesta, "Calendario de horario")
        self.assertContains(respuesta, "07:00 - 09:00")
        for dia in ("Lunes", "Martes", "Miércoles", "Jueves", "Viernes"):
            self.assertContains(respuesta, f'<th scope="col">{dia}</th>', html=True)
        self.assertNotContains(respuesta, '<th scope="col">Sábado</th>', html=True)
        self.assertContains(respuesta, "¡Choque! Algoritmos (P01) · A-101")
        self.assertContains(respuesta, "Detalle de choques")
        self.assertContains(respuesta, "<td>Docente</td>", html=True)
        self.assertContains(respuesta, "Martes 07:00")
        self.assertContains(respuesta, "Luis Pérez tiene dos clases a la misma hora")
        self.assertContains(respuesta, "Choque de docente: tiene dos clases a la misma hora.", count=2)
        self.assertEqual(respuesta.context["dia_activo"], 2)
        self.assertContains(respuesta, "disabled aria-describedby")

    def test_choque_con_un_horario_vigente_indica_la_carrera(self):
        publicado = self.Horario.objects.create(
            periodo=self.periodo, carrera=self.carrera_cd, version=1, estado="Publicado",
        )
        self.bloque(self.par_cd_1, self.doc_2, self.aula_1, horario=publicado)
        self.bloque(self.par_sw_1, self.doc_1, self.aula_1)

        respuesta = self.client.get(self.url)

        self.assertContains(respuesta, "El aula A-101 está asignada a la vez")
        self.assertContains(respuesta, "Cruza con el horario Publicado de Ciencia de Datos.")
        self.assertContains(respuesta, "disabled aria-describedby")

        propuesta = self.client.get(reverse("horarios:index"), {"horario_id": self.borrador.pk})
        self.assertEqual(propuesta.context["total_choques"], 1)
        self.assertContains(propuesta, "disabled aria-describedby")

    def test_una_copia_del_publicado_puede_enviarse_desde_propuesta_y_calendario(self):
        self.borrador.version = 2
        self.borrador.save(update_fields=["version"])
        publicado = self.Horario.objects.create(
            periodo=self.periodo, carrera=self.carrera_sw, version=1, estado="Publicado",
        )
        self.bloque(self.par_sw_1, self.doc_1, self.aula_1, horario=publicado)
        self.bloque(self.par_sw_2, self.doc_2, self.aula_2, dia=3, horario=publicado)
        self.bloque(self.par_sw_1, self.doc_1, self.aula_1)
        self.bloque(self.par_sw_2, self.doc_2, self.aula_2, dia=3)

        propuesta = reverse("horarios:index")
        respuestas = (
            self.client.get(propuesta, {"horario_id": self.borrador.pk}),
            self.client.get(self.url),
        )
        for respuesta in respuestas:
            with self.subTest(plantilla=respuesta.templates[0].name):
                self.assertEqual(respuesta.context["total_choques"], 0)
                self.assertContains(respuesta, "Enviar a aprobación")
                self.assertNotContains(respuesta, "disabled aria-describedby")

        envio = self.client.post(
            reverse("horarios:enviar_revision", args=[self.borrador.pk]), {"origen": "calendario"},
        )
        self.assertRedirects(envio, self.url)
        self.borrador.refresh_from_db()
        self.assertEqual(self.borrador.estado, "En revisión")
        self.assertEqual(self.client.get(reverse("horarios:mi_horario")).context["horario"].pk, publicado.pk)

    def test_sin_choques_se_puede_enviar_y_vuelve_al_calendario(self):
        self.bloque(self.par_sw_1, self.doc_1, self.aula_1)
        respuesta = self.client.get(self.url)
        self.assertContains(respuesta, "Sin choques de docente, aula ni paralelo")
        self.assertNotContains(respuesta, "Detalle de choques")
        self.assertNotContains(respuesta, "disabled aria-describedby")

        envio = self.client.post(
            reverse("horarios:enviar_revision", args=[self.borrador.pk]), {"origen": "calendario"},
        )

        self.assertRedirects(envio, self.url)

    def test_filtro_por_nivel_avisa_de_choques_fuera_del_filtro(self):
        plan = PlanEstudio.objects.create(carrera=self.carrera_sw, codigo="ISW-27", anio_vigencia=2027)
        PlanEstudioCurso.objects.create(plan=plan, curso=self.curso_1, nivel=1)
        PlanEstudioCurso.objects.create(plan=plan, curso=self.curso_2, nivel=2)
        self.bloque(self.par_sw_1, self.doc_1, self.aula_1, dia=1)
        self.bloque(self.par_sw_2, self.doc_2, self.aula_2, dia=3)
        self.bloque(self.par_sw_2, self.doc_2, self.aula_2, dia=3, inicio=8, fin=10)

        respuesta = self.client.get(self.url, {"nivel": "1"})

        self.assertEqual(respuesta.context["niveles"], [1, 2])
        self.assertContains(respuesta, "Algoritmos (P01)")
        self.assertEqual(
            [a.paralelo for d in respuesta.context["dias_semana"] for a in d["bloques"]], [self.par_sw_1],
        )
        self.assertContains(respuesta, "Hay choques en bloques de otros niveles.")
        self.assertContains(respuesta, "antes de enviar a aprobación")

    def test_selector_cambia_de_carrera_dentro_del_periodo(self):
        otro = self.Horario.objects.create(
            periodo=self.periodo, carrera=self.carrera_cd, version=1, estado="Borrador",
        )
        respuesta = self.client.get(self.url)
        self.assertContains(respuesta, "Ciencia de Datos · v1 (Borrador)")
        self.assertContains(respuesta, "Este horario no tiene bloques asignados.")

        cambio = self.client.get(self.url, {"horario": otro.pk})

        self.assertRedirects(cambio, reverse("horarios:calendario", args=[otro.pk]))

    def test_selector_permite_volver_a_versiones_anteriores(self):
        otra = self.Horario.objects.create(
            periodo=self.periodo, carrera=self.carrera_sw, version=2, estado="En revisión",
        )
        nueva = self.Horario.objects.create(
            periodo=self.periodo, carrera=self.carrera_sw, version=3, estado="Borrador",
        )
        url_nueva = reverse("horarios:calendario", args=[nueva.pk])
        respuesta = self.client.get(url_nueva)
        self.assertEqual(
            [h.pk for h in respuesta.context["horarios_periodo"]],
            [nueva.pk, otra.pk, self.borrador.pk],
        )
        self.assertRedirects(self.client.get(url_nueva, {"horario": self.borrador.pk}), self.url)

    def test_la_propuesta_enlaza_al_calendario(self):
        self.crear_choque_de_docente()
        propuesta = reverse("horarios:index")

        respuesta = self.client.get(propuesta, {"horario_id": self.borrador.pk})

        self.assertContains(respuesta, f'href="{self.url}"')
        self.assertContains(respuesta, "Ver en calendario")
        self.assertContains(respuesta, "Hay 1 choque.")
        self.assertContains(respuesta, f'href="{propuesta}?horario_id={self.borrador.pk}"')
