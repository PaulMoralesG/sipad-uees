import datetime

from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.test import TestCase

from . import models
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.urls import reverse

from .models import Campus, Carrera, Facultad, PlanEstudio, Curso

User = get_user_model()


class AcademicoTests(TestCase):
    def setUp(self):
        self.inst = models.Institucion.objects.create(nombre="UEES")
        self.fac = models.Facultad.objects.create(institucion=self.inst, codigo="FSI", nombre="Sistemas")

    def test_codigo_facultad_unico(self):
        with self.assertRaises(IntegrityError):
            models.Facultad.objects.create(institucion=self.inst, codigo="FSI", nombre="Otra")

    def test_periodo_fechas_validas(self):
        p = models.PeriodoAcademico(codigo="2026-2", fecha_inicio=datetime.date(2026, 12, 1), fecha_fin=datetime.date(2026, 9, 1))
        with self.assertRaises(ValidationError):
            p.full_clean()

    def test_horas_semanales_del_curso(self):
        c = models.Curso.objects.create(codigo="ISW2", nombre="Ingeniería de Software II", creditos=4,
                                        horas_teoria=2, horas_practica=1, horas_laboratorio=1)
        self.assertEqual(c.horas_semanales, 4)




class EstructuraInstitucionalHU03Tests(TestCase):
    def setUp(self):
        self.grupo_coord, _ = Group.objects.get_or_create(name="Coordinador")
        self.user = User.objects.create_user(username="coord_test", password="Password123!")
        self.user.groups.add(self.grupo_coord)
        self.client.login(username="coord_test", password="Password123!")

        self.campus = Campus.objects.create(codigo="SAM", nombre="Campus Samborondón", ciudad="Samborondón")
        self.facultad = Facultad.objects.create(campus=self.campus, codigo="FING", nombre="Ingeniería")
        self.carrera = Carrera.objects.create(
            facultad=self.facultad,
            codigo="ICOMP",
            nombre="Ingeniería en Computación",
            modalidad="PRESENCIAL",
            duracion_semestres=9,
        )

    def test_no_permite_codigos_duplicados_en_campus_facultad_carrera(self):
        # Campus duplicado (insensible a mayúsculas/minúsculas)
        resp_campus = self.client.post(
            reverse("academico:campus_crear"),
            {"codigo": "sam", "nombre": "Otro Campus", "ciudad": "Guayaquil", "activo": True},
        )
        self.assertEqual(resp_campus.status_code, 200)
        self.assertContains(resp_campus, "Ya existe un campus registrado con el código")

        # Facultad duplicada
        resp_fac = self.client.post(
            reverse("academico:facultad_crear"),
            {"campus": self.campus.id, "codigo": "fing", "nombre": "Otra Facultad", "activo": True},
        )
        self.assertEqual(resp_fac.status_code, 200)
        self.assertContains(resp_fac, "Ya existe una facultad registrada con el código")

        # Carrera duplicada
        resp_car = self.client.post(
            reverse("academico:carrera_crear"),
            {
                "facultad": self.facultad.id,
                "codigo": "icomp",
                "nombre": "Otra Carrera",
                "modalidad": "PRESENCIAL",
                "duracion_semestres": 8,
                "activo": True,
            },
        )
        self.assertEqual(resp_car.status_code, 200)
        self.assertContains(resp_car, "Ya existe una carrera registrada con el código")

    def test_no_permite_eliminar_carrera_con_planes_estudio_asociados(self):
        PlanEstudio.objects.create(
            carrera=self.carrera,
            codigo="MALLA-2026",
            nombre="Malla Curricular 2026",
            anio_vigencia=2026,
            vigente=True,
        )

        resp = self.client.post(reverse("academico:carrera_eliminar", args=[self.carrera.id]), follow=True)
        self.assertTrue(Carrera.objects.filter(id=self.carrera.id).exists())
        self.assertContains(resp, "porque tiene 1 plan(es) de estudio asociado(s)")

    def test_permite_eliminar_carrera_sin_planes_asociados(self):
        carrera_libre = Carrera.objects.create(
            facultad=self.facultad,
            codigo="ISW",
            nombre="Ingeniería de Software",
            modalidad="PRESENCIAL",
            duracion_semestres=8,
        )
        resp = self.client.post(reverse("academico:carrera_eliminar", args=[carrera_libre.id]), follow=True)
        self.assertFalse(Carrera.objects.filter(id=carrera_libre.id).exists())
        self.assertContains(resp, "eliminada correctamente")

class PlanesYCursosHU04Tests(TestCase):
    def setUp(self):
        self.grupo_coord, _ = Group.objects.get_or_create(name="Coordinador")
        self.user = User.objects.create_user(username="coord_hu04", password="Password123!")
        self.user.groups.add(self.grupo_coord)
        self.client.login(username="coord_hu04", password="Password123!")

        self.campus = Campus.objects.create(codigo="SAM", nombre="Campus Samborondón", ciudad="Samborondón")
        self.facultad = Facultad.objects.create(campus=self.campus, codigo="FING", nombre="Ingeniería")
        self.carrera = Carrera.objects.create(
            facultad=self.facultad,
            codigo="ICOMP",
            nombre="Ingeniería en Computación",
            modalidad="PRESENCIAL",
            duracion_semestres=9,
        )
        self.plan = PlanEstudio.objects.create(
            carrera=self.carrera,
            codigo="ICOMP-2026",
            nombre="Malla 2026",
            anio_vigencia=2026,
            vigente=True,
        )
        self.curso = Curso.objects.create(
            plan_estudio=self.plan,
            codigo="COMP-101",
            nombre="Fundamentos de Programación",
            nivel=1,
            creditos=4,
            horas_teoricas=2,
            horas_practicas=2,
            tipo_aula_requerida="LABORATORIO",
        )

    def test_no_permite_codigos_duplicados_en_planes_ni_cursos(self):
        resp_plan = self.client.post(
            reverse("academico:plan_crear"),
            {
                "carrera": self.carrera.id,
                "codigo": "icomp-2026",
                "nombre": "Malla Duplicada",
                "anio_vigencia": 2027,
                "vigente": True,
            },
        )
        self.assertEqual(resp_plan.status_code, 200)
        self.assertContains(resp_plan, "Ya existe un plan de estudio registrado con el código")

        resp_curso = self.client.post(
            reverse("academico:curso_crear"),
            {
                "plan_estudio": self.plan.id,
                "codigo": "comp-101",
                "nombre": "Curso Duplicado",
                "nivel": 1,
                "creditos": 3,
                "horas_teoricas": 3,
                "horas_practicas": 0,
                "tipo_aula_requerida": "AULA",
                "activo": True,
            },
        )
        self.assertEqual(resp_curso.status_code, 200)
        self.assertContains(resp_curso, "Ya existe un curso registrado con el código")

    def test_valida_nivel_maximo_carrera_y_horas_mayores_a_cero(self):
        resp_nivel = self.client.post(
            reverse("academico:curso_crear"),
            {
                "plan_estudio": self.plan.id,
                "codigo": "COMP-999",
                "nombre": "Curso Nivel Inválido",
                "nivel": 11,  # Carrera tiene 9 semestres
                "creditos": 3,
                "horas_teoricas": 2,
                "horas_practicas": 1,
                "tipo_aula_requerida": "AULA",
                "activo": True,
            },
        )
        self.assertEqual(resp_nivel.status_code, 200)
        self.assertContains(resp_nivel, "El nivel debe estar entre 1 y 9")

        resp_horas = self.client.post(
            reverse("academico:curso_crear"),
            {
                "plan_estudio": self.plan.id,
                "codigo": "COMP-998",
                "nombre": "Curso Sin Horas",
                "nivel": 2,
                "creditos": 3,
                "horas_teoricas": 0,
                "horas_practicas": 0,
                "tipo_aula_requerida": "AULA",
                "activo": True,
            },
        )
        self.assertEqual(resp_horas.status_code, 200)
        self.assertContains(resp_horas, "debe ser mayor a 0")

    def test_no_permite_eliminar_plan_con_cursos_asociados(self):
        resp = self.client.post(reverse("academico:plan_eliminar", args=[self.plan.id]), follow=True)
        self.assertTrue(PlanEstudio.objects.filter(id=self.plan.id).exists())
        self.assertContains(resp, "porque tiene 1 curso(s) asociado(s)")

    def test_permite_eliminar_curso_sin_dependencias_y_luego_plan(self):
        resp_curso = self.client.post(reverse("academico:curso_eliminar", args=[self.curso.id]), follow=True)
        self.assertFalse(Curso.objects.filter(id=self.curso.id).exists())
        self.assertContains(resp_curso, "eliminado correctamente")

        resp_plan = self.client.post(reverse("academico:plan_eliminar", args=[self.plan.id]), follow=True)
        self.assertFalse(PlanEstudio.objects.filter(id=self.plan.id).exists())
        self.assertContains(resp_plan, "eliminado correctamente")        