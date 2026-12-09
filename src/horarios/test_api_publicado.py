"""Consulta del horario publicado vigente (HU14 / SIPAD-129)."""
import datetime as dt

from django.contrib.auth.models import Group, User
from django.test import TestCase
from django.urls import reverse

from academico.models import PeriodoAcademico

from .tests import EscenarioChoquesHU11, H


class ConsultaPublicadoSIPAD129Tests(EscenarioChoquesHU11, TestCase):
    def setUp(self):
        super().setUp()
        self.url = reverse("horario_publicado")
        self.docente_user = self.usuario("doc_129", "Docente", email="egomez@uees.edu.ec")
        self.coordinador = self.usuario("coord_129", "Coordinador académico")
        self.publicado = self.Horario.objects.create(
            periodo=self.periodo, carrera=self.carrera_sw, version=1, estado="Publicado",
        )
        self.lunes = self.bloque(self.par_sw_1, self.doc_1, self.aula_1, dia=1)
        self.martes = self.bloque(self.par_sw_2, self.doc_2, self.aula_2, dia=2)

    def usuario(self, nombre, rol, email=""):
        usuario = User.objects.create_user(username=nombre, password="Password123!", email=email)
        usuario.groups.add(Group.objects.get(name=rol))
        return usuario

    def bloque(self, paralelo, docente, aula, dia, horario=None):
        return self.AsignacionHorario.objects.create(
            horario=horario or self.publicado, paralelo=paralelo, docente=docente, recurso=aula,
            dia_semana=dia, hora_inicio=H(8, 0), hora_fin=H(10, 0),
        )

    def test_la_consulta_abierta_devuelve_el_publicado_y_filtra(self):
        # Coordinación consulta sin límite; el límite del estudiante se prueba en test_restriccion_estudiante.
        self.client.force_login(self.coordinador)
        todo = self.client.get(self.url)
        self.assertEqual(todo.status_code, 200)
        self.assertEqual(todo.json()["total"], 2)
        self.assertEqual(todo.json()["horarios"][0]["version"], 1)
        self.assertEqual(todo.json()["asignaciones"][0]["dia"], "Lunes")

        por_docente = self.client.get(self.url, {"docente": self.doc_1.pk})
        self.assertEqual([fila["curso"] for fila in por_docente.json()["asignaciones"]], ["Algoritmos"])

        por_paralelo = self.client.get(self.url, {"paralelo": self.par_sw_2.pk})
        self.assertEqual([fila["aula"] for fila in por_paralelo.json()["asignaciones"]], ["A-102"])

        por_aula = self.client.get(self.url, {"aula": self.aula_1.pk, "docente": self.doc_2.pk})
        self.assertEqual(por_aula.json()["total"], 0)

    def test_el_docente_ve_sus_clases_si_no_pide_otro_filtro(self):
        self.client.force_login(self.docente_user)
        propio = self.client.get(self.url)
        todos = self.client.get(self.url, {"docente": ""})
        self.assertEqual([fila["docente"] for fila in propio.json()["asignaciones"]], ["Elena Gómez"])
        self.assertEqual(todos.json()["total"], 2)

    def test_una_version_posterior_no_reemplaza_al_publicado_hasta_publicarse(self):
        borrador = self.Horario.objects.create(
            periodo=self.periodo, carrera=self.carrera_sw, version=2, estado="Borrador",
        )
        self.bloque(self.par_sw_1, self.doc_1, self.aula_2, dia=4, horario=borrador)
        self.client.force_login(self.coordinador)
        vigente = self.client.get(self.url)
        self.assertEqual(vigente.json()["horarios"][0]["id"], self.publicado.pk)
        self.assertNotIn("A-102", [fila["aula"] for fila in vigente.json()["asignaciones"] if fila["dia"] == "Jueves"])

        borrador.estado = "Publicado"
        borrador.save(update_fields=["estado"])
        reemplazo = self.client.get(self.url)
        self.publicado.refresh_from_db()
        self.assertEqual(self.publicado.estado, "Publicado")
        self.assertEqual(reemplazo.json()["horarios"][0]["version"], 2)
        self.assertNotEqual(reemplazo.json()["horarios"][0]["id"], self.publicado.pk)
        self.assertEqual(reemplazo.json()["asignaciones"][0]["aula"], "A-102")
        self.assertNotIn(self.lunes.pk, [fila["id"] for fila in reemplazo.json()["asignaciones"]])

    def test_solo_el_periodo_publicado_mas_reciente_y_permisos(self):
        anterior = PeriodoAcademico.objects.create(
            codigo="2026-2", fecha_inicio=dt.date(2026, 10, 1), fecha_fin=dt.date(2027, 2, 28),
        )
        viejo = self.Horario.objects.create(
            periodo=anterior, carrera=self.carrera_sw, version=1, estado="Publicado",
        )
        self.bloque(self.par_sw_1, self.doc_1, self.aula_1, dia=3, horario=viejo)
        self.client.force_login(self.coordinador)
        actual = self.client.get(self.url)
        self.assertEqual(actual.json()["periodo"]["codigo"], "2027-1")
        pedido = self.client.get(self.url, {"periodo": anterior.pk})
        self.assertEqual([fila["dia"] for fila in pedido.json()["asignaciones"]], ["Miércoles"])

        self.assertEqual(self.client.get(self.url, {"docente": "abc"}).status_code, 400)
        self.assertEqual(self.client.get(self.url, {"aula": 999999}).status_code, 404)
        self.client.force_login(User.objects.create_user(username="sin_rol_129"))
        self.assertEqual(self.client.get(self.url).status_code, 403)
        self.client.logout()
        self.assertEqual(self.client.get(self.url).status_code, 401)

    def test_coordinacion_consulta_el_horario_publicado(self):
        self.client.force_login(self.coordinador)
        respuesta = self.client.get(self.url)
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta.json()["total"], 2)
        self.assertEqual(respuesta.json()["horarios"][0]["id"], self.publicado.pk)

    def test_vigencia_independiente_por_carrera_con_una_aprobacion_posterior(self):
        self.Horario.objects.create(
            periodo=self.periodo, carrera=self.carrera_sw, version=2, estado="Aprobado",
        )
        otra_carrera = self.Horario.objects.create(
            periodo=self.periodo, carrera=self.carrera_cd, version=1, estado="Publicado",
        )
        otro_bloque = self.bloque(self.par_cd_1, self.doc_1, self.aula_2, dia=3, horario=otra_carrera)
        self.client.force_login(self.coordinador)

        todo = self.client.get(self.url).json()
        self.assertCountEqual([h["id"] for h in todo["horarios"]], [self.publicado.pk, otra_carrera.pk])
        filtrado = self.client.get(self.url, {"carrera": self.carrera_cd.pk}).json()
        self.assertEqual([h["id"] for h in filtrado["horarios"]], [otra_carrera.pk])
        self.assertEqual([a["id"] for a in filtrado["asignaciones"]], [otro_bloque.pk])

    def test_identificador_fuera_de_rango_devuelve_el_nombre_del_filtro(self):
        self.client.force_login(self.coordinador)
        for valor in ("0", str(2**63), "9" * 20):
            with self.subTest(valor=valor):
                respuesta = self.client.get(self.url, {"aula": valor})
                self.assertEqual(respuesta.status_code, 400)
                self.assertEqual(respuesta.json(), {"error": "Filtro inválido: aula."})

    def test_sin_publicado_avisa_y_no_muestra_un_aprobado(self):
        self.publicado.estado = "Aprobado"
        self.publicado.save(update_fields=["estado"])
        self.client.force_login(self.coordinador)
        respuesta = self.client.get(self.url)
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta.json()["total"], 0)
        self.assertIn("no hay un horario publicado", respuesta.json()["motivo"])
