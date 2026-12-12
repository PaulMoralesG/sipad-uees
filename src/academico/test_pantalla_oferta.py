"""Pantalla de planes y cursos segun el wireframe HU04 (SIPAD-76)."""
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.test import TestCase
from django.urls import reverse

from . import models


class PantallaOfertaTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user(username="coord.pantalla")
        cls.user.groups.add(Group.objects.get(name="Coordinador académico"))
        institucion = models.Institucion.objects.create(nombre="UEES")
        facultad = models.Facultad.objects.create(institucion=institucion, codigo="FING", nombre="Ingeniería")
        cls.carrera = models.Carrera.objects.create(facultad=facultad, codigo="ISW", nombre="Software")
        cls.plan = models.PlanEstudio.objects.create(carrera=cls.carrera, codigo="P01", anio_vigencia=2026)
        cls.curso = models.Curso.objects.create(codigo="BD101", nombre="Bases de Datos", creditos=4, horas_teoria=2)
        cls.vinculo = models.PlanEstudioCurso.objects.create(plan=cls.plan, curso=cls.curso, nivel=1)

    def setUp(self):
        self.client.force_login(self.user)

    def lista(self, **filtros):
        return self.client.get(reverse("academico:oferta_index"), {"tab": "cursos", **filtros})

    def test_columnas_de_horas(self):
        respuesta = self.lista()
        for columna in ("Teoría", "Práctica", "Laboratorio", "Total h/sem"):
            self.assertContains(respuesta, f'<th scope="col">{columna}</th>', html=True)
        self.assertContains(respuesta, "+ Nuevo curso")

    def test_quitar_solo_aparece_al_filtrar_por_plan(self):
        quitar = reverse("academico:plan_desvincular_curso", args=[self.plan.pk, self.vinculo.pk])
        self.assertNotContains(self.lista(), quitar)
        self.assertContains(self.lista(plan=self.plan.pk), quitar)
        self.assertNotContains(
            self.lista(plan=self.plan.pk), reverse("academico:curso_eliminar", args=[self.curso.pk])
        )

    def test_filtros_con_etiqueta_visible_y_tablas_accesibles(self):
        cursos = self.lista()
        self.assertContains(cursos, '<label for="filtro-carrera" class="mb-0 text-nowrap">Carrera:</label>', html=True)
        self.assertContains(cursos, '<label for="filtro-plan" class="mb-0 text-nowrap">Plan de estudio:</label>', html=True)
        self.assertContains(cursos, 'role="region" aria-label="Tabla de cursos" tabindex="0"')
        self.assertContains(cursos, '<button type="submit" class="btn btn-outline-secondary">Filtrar</button>', html=True)
        planes = self.client.get(reverse("academico:oferta_index"), {"tab": "planes"})
        self.assertContains(planes, 'role="region" aria-label="Tabla de planes de estudio" tabindex="0"')
        detalle = self.client.get(reverse("academico:plan_detail", args=[self.plan.pk]))
        self.assertContains(detalle, 'role="region" aria-label="Cursos asociados al plan" tabindex="0"')

    def test_quitar_conserva_el_curso_y_sus_otros_planes(self):
        otro_plan = models.PlanEstudio.objects.create(carrera=self.carrera, codigo="P02", anio_vigencia=2027)
        models.PlanEstudioCurso.objects.create(plan=otro_plan, curso=self.curso, nivel=4)
        respuesta = self.lista(carrera=self.carrera.pk, plan=self.plan.pk, q=self.curso.codigo)
        self.assertContains(respuesta, "P01 (ISW) · Nivel 1")
        self.assertContains(respuesta, "P02 (ISW) · Nivel 4")

        quitar = reverse("academico:plan_desvincular_curso", args=[self.plan.pk, self.vinculo.pk])
        self.assertRedirects(self.client.post(quitar), reverse("academico:plan_detail", args=[self.plan.pk]))
        self.assertEqual(self.curso.planes.get(), otro_plan)
        self.assertNotContains(self.lista(plan=self.plan.pk), self.curso.nombre)

    def test_formulario_agrupa_las_horas(self):
        respuesta = self.client.get(reverse("academico:curso_crear"))
        self.assertContains(respuesta, "Horas semanales")
        for campo in ("horas_teoria", "horas_practica", "horas_laboratorio", "creditos", "activo"):
            self.assertContains(respuesta, f'name="{campo}"')
