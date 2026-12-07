"""Pantalla de docentes según el wireframe HU06 (SIPAD-84)."""
from django.test import TestCase
from django.urls import reverse

from . import models
from .test_catalogo_base import CatalogoBase


class PantallaDocentesTests(CatalogoBase, TestCase):
    def datos(self, **cambios):
        datos = {
            "cedula": "0912345678", "nombres": "María Torres", "departamento": self.departamento.pk,
            "email": "mtorres@uees.edu.ec", "tipo_contrato": "Tiempo completo", "carga_maxima": 20,
            "campus": [self.campus_a.pk, self.campus_b.pk], "cursos": [self.curso_a.pk],
            "periodo_valor": self.periodo.pk, "valor_hora": "25.00",
        }
        datos.update(cambios)
        return datos

    def crear(self):
        self.client.post(reverse("academico:docente_crear"), self.datos())
        return models.Docente.objects.get(cedula="0912345678")

    def test_lista_con_columnas_busqueda_y_menu_de_acciones(self):
        docente = self.crear()
        respuesta = self.client.get(reverse("academico:docente_lista"))
        for columna in ("Cédula", "Nombre", "Departamento", "Campus", "Cursos", "Valor hora"):
            self.assertContains(respuesta, f'<th scope="col">{columna}</th>', html=True)
        self.assertContains(respuesta, "$25.00")
        self.assertContains(respuesta, "Samborondón, Quito")
        self.assertContains(respuesta, f'aria-controls="acciones-docente-{docente.pk}"')
        self.assertContains(respuesta, "Esta acción no se puede deshacer.")
        for q in ("0912", "torres"):
            self.assertContains(self.client.get(reverse("academico:docente_lista"), {"q": q}), "María Torres")
        sin_resultados = self.client.get(reverse("academico:docente_lista"), {"q": "zzz"})
        self.assertContains(sin_resultados, "No se encontraron docentes.")

    def test_alta_en_ventana_guarda_campus_cursos_y_valor(self):
        ventana = self.client.get(reverse("academico:docente_crear"))
        self.assertContains(ventana, "<dialog")
        self.assertContains(ventana, "Registrar docente")
        self.assertEqual(ventana.context["ventana"]["form"].fields["periodo_valor"].initial, self.periodo.pk)

        respuesta = self.client.post(reverse("academico:docente_crear"), self.datos(), follow=True)

        self.assertContains(respuesta, "Docente registrado correctamente.")
        docente = models.Docente.objects.get(cedula="0912345678")
        self.assertEqual(docente.campus.count(), 2)
        self.assertEqual(list(docente.cursos.all()), [self.curso_a])

    def test_campus_y_valor_hora_son_obligatorios(self):
        respuesta = self.client.post(
            reverse("academico:docente_crear"), self.datos(campus=[], valor_hora=""),
        )
        self.assertContains(respuesta, "Elige al menos un campus.")
        self.assertIn("valor_hora", respuesta.context["ventana"]["form"].errors)
        self.assertFalse(models.Docente.objects.exists())

    def test_editar_bloquea_la_cedula_y_conserva_la_prioridad(self):
        docente = self.crear()
        models.DocenteCurso.objects.filter(docente=docente).update(prioridad=3)
        editar = reverse("academico:docente_editar", args=[docente.pk])
        ventana = self.client.get(editar)
        self.assertTrue(ventana.context["ventana"]["form"].fields["cedula"].disabled)

        self.client.post(editar, self.datos(cedula="9999999999", cursos=[self.curso_a.pk, self.curso_b.pk]))

        docente.refresh_from_db()
        self.assertEqual(docente.cedula, "0912345678")
        prioridades = dict(models.DocenteCurso.objects.values_list("curso_id", "prioridad"))
        self.assertEqual(prioridades, {self.curso_a.pk: 3, self.curso_b.pk: 1})

    def test_la_ruta_de_asignaciones_valida_antes_de_reemplazar(self):
        docente = self.crear()
        ruta = reverse("academico:docente_campus", args=[docente.pk])

        self.client.post(ruta, {"campus": [999999], "cursos": [self.curso_b.pk]})
        self.client.post(ruta, {})

        self.assertEqual(docente.campus.count(), 2)
        self.assertEqual(list(docente.cursos.all()), [self.curso_a])
        self.assertRedirects(self.client.get(ruta), reverse("academico:docente_editar", args=[docente.pk]))

        self.client.post(ruta, {"campus": [self.campus_a.pk], "cursos": [999999]})
        self.assertEqual(docente.campus.count(), 2)
        self.assertEqual(list(docente.cursos.all()), [self.curso_a])

        self.client.post(ruta, {"campus": [self.campus_a.pk], "cursos": []})
        self.assertEqual(list(docente.campus.all()), [self.campus_a])
        self.assertFalse(docente.cursos.exists())

    def test_guardar_conserva_la_busqueda(self):
        docente = self.crear()
        editar = reverse("academico:docente_editar", args=[docente.pk]) + "?q=torres"
        self.assertRedirects(
            self.client.post(editar, self.datos()), reverse("academico:docente_lista") + "?q=torres",
        )
