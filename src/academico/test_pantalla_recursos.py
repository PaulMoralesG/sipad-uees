"""Pantalla de aulas y laboratorios segun el wireframe HU08 (SIPAD-96)."""
from django.test import TestCase
from django.urls import reverse

from . import models
from .test_catalogo_base import CatalogoBase


class PantallaRecursosTests(CatalogoBase, TestCase):
    def crear(self, campus, codigo):
        return models.Recurso.objects.create(campus=campus, codigo=codigo, capacidad=30)

    def test_columnas_y_filtros(self):
        self.crear(self.campus_a, "A-101")
        self.crear(self.campus_b, "L-201")
        url = reverse("academico:recurso_lista")
        respuesta = self.client.get(url)
        for columna in ("Código", "Campus", "Capacidad", "Tipos de uso"):
            self.assertContains(respuesta, f'<th scope="col">{columna}</th>', html=True)
        self.assertContains(respuesta, 'role="region" aria-label="Tabla de aulas y laboratorios" tabindex="0"')
        self.assertContains(respuesta, 'for="filtro-campus"')
        self.assertContains(respuesta, ">Filtrar</button>")
        por_campus = self.client.get(url, {"campus": self.campus_b.pk})
        self.assertContains(por_campus, "L-201")
        self.assertNotContains(por_campus, "A-101")
        por_codigo = self.client.get(url, {"campus": self.campus_a.pk, "q": "a-1"})
        self.assertContains(por_codigo, "A-101")
        self.assertNotContains(por_codigo, "L-201")

    def test_tipos_de_uso_tienen_nombre_de_grupo_y_error_asociado(self):
        respuesta = self.client.post(
            reverse("academico:recurso_crear"),
            {"campus": self.campus_a.pk, "codigo": "SIN-TIPOS", "capacidad": 20},
        )
        self.assertContains(respuesta, '<fieldset aria-describedby="id_tipos_uso_error">')
        self.assertContains(respuesta, '<legend class="form-label fs-6">Tipos de uso (puedes elegir varios) *</legend>')
        self.assertContains(respuesta, 'id="id_tipos_uso_error"')
        self.assertFalse(models.Recurso.objects.filter(codigo="SIN-TIPOS").exists())

    def test_codigo_repetido_en_el_mismo_campus(self):
        self.crear(self.campus_a, "A-101")
        teoria = models.TipoUso.objects.get(nombre="Teoría")
        datos = {"campus": self.campus_a.pk, "codigo": "a-101", "capacidad": 20, "tipos_uso": [teoria.pk]}
        respuesta = self.client.post(reverse("academico:recurso_crear"), datos)
        self.assertContains(respuesta, "Ya existe un recurso con ese código en este campus.")
        datos["campus"] = self.campus_b.pk
        self.assertEqual(self.client.post(reverse("academico:recurso_crear"), datos).status_code, 302)
        self.assertEqual(models.Recurso.objects.count(), 2)

    def test_registrar_abre_una_ventana_sobre_la_lista(self):
        self.crear(self.campus_a, "A-101")
        respuesta = self.client.get(reverse("academico:recurso_crear"))
        self.assertContains(respuesta, '<dialog id="modal-recurso"')
        self.assertContains(respuesta, "Registrar recurso")
        self.assertContains(respuesta, "Selecciona...")
        self.assertContains(respuesta, f'data-cerrar="{reverse("academico:recurso_lista")}#foco-nuevo-recurso"')
        self.assertContains(respuesta, "A-101")
        ventana = respuesta.content.decode().split("<dialog", 1)[1]
        self.assertLess(ventana.index('name="codigo"'), ventana.index('name="campus"'))

    def test_editar_precarga_los_datos_en_la_ventana(self):
        recurso = self.crear(self.campus_a, "A-101")
        respuesta = self.client.get(reverse("academico:recurso_editar", args=[recurso.pk]))
        self.assertContains(respuesta, "Editar recurso A-101")
        self.assertContains(respuesta, 'value="A-101"')
        self.assertContains(respuesta, f'data-cerrar="{reverse("academico:recurso_lista")}#foco-editar-recurso-{recurso.pk}"')

    def test_cada_fila_tiene_menu_de_acciones(self):
        recurso = self.crear(self.campus_a, "A-101")
        respuesta = self.client.get(reverse("academico:recurso_lista"))
        menu = f"acciones-recurso-{recurso.pk}"
        self.assertContains(respuesta, f'aria-label="Acciones de A-101" aria-controls="{menu}" aria-expanded="false"')
        contenido = respuesta.content.decode().split(f'id="{menu}"', 1)[1].split("</tr>", 1)[0]
        self.assertIn(reverse("academico:recurso_editar", args=[recurso.pk]), contenido)
        self.assertIn(reverse("academico:recurso_eliminar", args=[recurso.pk]), contenido)

    def test_la_lista_sola_no_abre_la_ventana(self):
        self.assertNotContains(self.client.get(reverse("academico:recurso_lista")), "<dialog")

    def test_ventana_conserva_los_filtros_al_cerrar_y_guardar(self):
        recurso = self.crear(self.campus_a, "A-101")
        self.crear(self.campus_b, "L-201")
        sufijo = f"?q=A-101&campus={self.campus_a.pk}"
        base = reverse("academico:recurso_lista")
        crear = reverse("academico:recurso_crear")
        editar = reverse("academico:recurso_editar", args=[recurso.pk])
        lista = self.client.get(base + sufijo)
        for ruta in (crear, editar):
            self.assertContains(lista, (ruta + sufijo).replace("&", "&amp;"))

        ventana = self.client.get(editar + sufijo)
        cierre = f'{base}{sufijo.replace("&", "&amp;")}#foco-editar-recurso-{recurso.pk}'
        self.assertContains(ventana, f'data-cerrar="{cierre}"')
        self.assertContains(ventana, f'href="{cierre}"', count=2)
        self.assertNotContains(ventana, "L-201")

        datos = {"codigo": recurso.codigo, "campus": self.campus_a.pk, "capacidad": 24,
                 "tipos_uso": [models.TipoUso.objects.get(nombre="Teoría").pk]}
        respuesta = self.client.post(editar + sufijo, datos)
        self.assertRedirects(respuesta, base + sufijo)
        recurso.refresh_from_db()
        self.assertEqual(recurso.capacidad, 24)
