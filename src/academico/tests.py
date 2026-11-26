import datetime

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.db.models import ProtectedError
from django.test import TestCase
from django.urls import reverse

from auditoria.models import Auditoria

from . import models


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
    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user(username="coordinador")
        cls.user.groups.add(Group.objects.get(name="Coordinador académico"))
        cls.institucion = models.Institucion.objects.create(nombre="UEES")
        cls.campus = models.Campus.objects.create(institucion=cls.institucion, nombre="Samborondón")
        cls.facultad = models.Facultad.objects.create(institucion=cls.institucion, codigo="FING", nombre="Ingeniería")
        cls.carrera = models.Carrera.objects.create(facultad=cls.facultad, codigo="ICOMP", nombre="Computación")

    def setUp(self):
        self.client.force_login(self.user)

    def test_rechaza_codigos_duplicados_en_facultad_y_carrera(self):
        casos = [
            ("facultad", {"institucion": self.institucion.pk, "codigo": "fing", "nombre": "Otra"}, models.Facultad),
            ("carrera", {"facultad": self.facultad.pk, "codigo": "icomp", "nombre": "Otra", "modalidad": "Presencial"}, models.Carrera),
        ]
        for entidad, datos, modelo in casos:
            with self.subTest(entidad=entidad):
                respuesta = self.client.post(reverse(f"academico:{entidad}_crear"), datos)
                self.assertContains(respuesta, "Ya existe un registro con el código")
                self.assertEqual(modelo.objects.count(), 1)

    def test_registra_edita_y_audita_campus(self):
        respuesta = self.client.post(
            reverse("academico:campus_crear"),
            {"institucion": self.institucion.pk, "nombre": "Campus Quito", "ciudad": "Quito"},
            follow=True,
        )
        self.assertContains(respuesta, "Campus Quito")
        campus = models.Campus.objects.get(nombre="Campus Quito")
        respuesta = self.client.post(
            reverse("academico:campus_editar", args=[campus.pk]),
            {"institucion": self.institucion.pk, "nombre": "Campus Centro", "ciudad": "Quito"},
            follow=True,
        )
        self.assertContains(respuesta, "Campus Centro")
        campus.refresh_from_db()
        self.assertEqual(campus.nombre, "Campus Centro")
        self.assertCountEqual(
            Auditoria.objects.filter(usuario=self.user, entidad="campus").values_list("accion", flat=True),
            ["CREAR", "MODIFICAR"],
        )

    def test_impide_eliminar_carrera_con_planes(self):
        plan = models.PlanEstudio.objects.create(carrera=self.carrera, codigo="P01", anio_vigencia=2026)
        respuesta = self.client.post(reverse("academico:carrera_eliminar", args=[self.carrera.pk]), follow=True)
        self.assertContains(respuesta, "porque tiene 1 plan(es) de estudio asociado(s)")
        self.assertTrue(models.PlanEstudio.objects.filter(pk=plan.pk).exists())
        self.assertTrue(models.Carrera.objects.filter(pk=self.carrera.pk).exists())
        self.assertFalse(Auditoria.objects.filter(accion="ELIMINAR").exists())

    def test_admite_eliminar_carrera_sin_planes_solo_por_post(self):
        url = reverse("academico:carrera_eliminar", args=[self.carrera.pk])
        self.assertEqual(self.client.get(url).status_code, 405)
        respuesta = self.client.post(url, follow=True)
        self.assertContains(respuesta, "eliminada correctamente")
        self.assertFalse(models.Carrera.objects.filter(pk=self.carrera.pk).exists())
        self.assertTrue(Auditoria.objects.filter(entidad="carrera", accion="ELIMINAR", usuario=self.user).exists())

    def test_usuario_sin_rol_no_puede_escribir(self):
        usuario = get_user_model().objects.create_user(username="sin_rol")
        self.client.force_login(usuario)
        respuesta = self.client.post(reverse("academico:carrera_eliminar", args=[self.carrera.pk]))
        self.assertEqual(respuesta.status_code, 302)
        self.assertTrue(respuesta.url.startswith(reverse("login") + "?next="))
        self.assertTrue(models.Carrera.objects.filter(pk=self.carrera.pk).exists())


class PlanesYCursosHU04Tests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user(username="coordinador_oferta")
        cls.user.groups.add(Group.objects.get(name="Coordinador académico"))
        institucion = models.Institucion.objects.create(nombre="UEES")
        facultad = models.Facultad.objects.create(institucion=institucion, codigo="FING", nombre="Ingeniería")
        cls.carrera = models.Carrera.objects.create(facultad=facultad, codigo="ICOMP", nombre="Computación")
        cls.plan = models.PlanEstudio.objects.create(carrera=cls.carrera, codigo="P01", anio_vigencia=2026)
        cls.otro_plan = models.PlanEstudio.objects.create(carrera=cls.carrera, codigo="P02", anio_vigencia=2027)

    def setUp(self):
        self.client.force_login(self.user)

    def datos_curso(self, **cambios):
        datos = {
            "codigo": "COMP-101",
            "nombre": "Fundamentos de Programación",
            "creditos": 4,
            "horas_teoria": 2,
            "horas_practica": 1,
            "horas_laboratorio": 1,
            "planes-TOTAL_FORMS": 2,
            "planes-INITIAL_FORMS": 0,
            "planes-0-plan": self.plan.pk,
            "planes-0-nivel": 1,
            "planes-1-plan": self.otro_plan.pk,
            "planes-1-nivel": 2,
        }
        datos.update(cambios)
        return datos

    def test_persiste_horas_y_varios_planes_y_permite_retirar_un_vinculo(self):
        respuesta = self.client.post(reverse("academico:curso_crear"), self.datos_curso(), follow=True)
        self.assertContains(respuesta, "2T / 1P / 1L")
        curso = models.Curso.objects.get(codigo="COMP-101")
        self.assertEqual(curso.horas_semanales, 4)
        vinculos = list(curso.planestudiocurso_set.order_by("pk"))
        self.assertEqual([(v.plan_id, v.nivel) for v in vinculos], [(self.plan.pk, 1), (self.otro_plan.pk, 2)])
        respuesta = self.client.post(
            reverse("academico:curso_editar", args=[curso.pk]),
            self.datos_curso(**{
                "horas_teoria": 3,
                "planes-INITIAL_FORMS": 2,
                "planes-0-id": vinculos[0].pk,
                "planes-0-DELETE": "on",
                "planes-1-id": vinculos[1].pk,
            }),
            follow=True,
        )
        self.assertContains(respuesta, "3T / 1P / 1L")
        curso.refresh_from_db()
        self.assertEqual(curso.horas_semanales, 5)
        self.assertEqual(curso.planes.get(), self.otro_plan)
        lista = reverse("academico:oferta_index")
        self.assertNotContains(self.client.get(lista, {"tab": "cursos", "plan": self.plan.pk}), curso.nombre)
        self.assertContains(self.client.get(lista, {"tab": "cursos", "plan": self.otro_plan.pk}), curso.nombre)

    def test_rechaza_codigo_duplicado_de_plan_y_curso(self):
        respuesta = self.client.post(
            reverse("academico:plan_crear"),
            {"carrera": self.carrera.pk, "codigo": "p01", "anio_vigencia": 2027, "estado": "Vigente"},
        )
        self.assertContains(respuesta, "Ya existe un registro con el código")
        self.client.post(reverse("academico:curso_crear"), self.datos_curso())
        respuesta = self.client.post(reverse("academico:curso_crear"), self.datos_curso(codigo="comp-101"))
        self.assertContains(respuesta, "Ya existe un registro con el código")
        self.assertEqual(models.Curso.objects.count(), 1)

    def test_rechaza_nivel_invalido_horas_y_vinculo_duplicado(self):
        url = reverse("academico:curso_crear")
        respuesta = self.client.post(url, self.datos_curso(**{"planes-0-nivel": 0}))
        self.assertEqual(respuesta.status_code, 200)
        self.assertTrue(respuesta.context["vinculos"].forms[0].errors["nivel"])
        respuesta = self.client.post(url, self.datos_curso(horas_teoria=0, horas_practica=0, horas_laboratorio=0))
        self.assertContains(respuesta, "debe ser mayor a 0")
        respuesta = self.client.post(url, self.datos_curso(horas_teoria=-1))
        self.assertIn("horas_teoria", respuesta.context["form"].errors)
        respuesta = self.client.post(url, self.datos_curso(**{"planes-1-plan": self.plan.pk}))
        self.assertTrue(respuesta.context["vinculos"].non_form_errors())
        self.assertFalse(models.Curso.objects.exists())

    def test_protege_plan_y_curso_vinculados_y_admite_eliminar_sin_vinculos(self):
        self.client.post(reverse("academico:curso_crear"), self.datos_curso())
        curso = models.Curso.objects.get()
        url_plan = reverse("academico:plan_eliminar", args=[self.plan.pk])
        url_curso = reverse("academico:curso_eliminar", args=[curso.pk])
        respuesta = self.client.post(url_plan, follow=True)
        self.assertContains(respuesta, "porque tiene 1 curso(s) asociado(s)")
        self.client.post(url_curso)
        self.assertTrue(models.Curso.objects.filter(pk=curso.pk).exists())
        self.assertTrue(models.PlanEstudio.objects.filter(pk=self.plan.pk).exists())

        curso.planestudiocurso_set.all().delete()
        self.assertContains(self.client.post(url_curso, follow=True), "eliminado correctamente")
        self.assertContains(self.client.post(url_plan, follow=True), "eliminado correctamente")
        self.assertFalse(models.Curso.objects.filter(pk=curso.pk).exists())
        self.assertFalse(models.PlanEstudio.objects.filter(pk=self.plan.pk).exists())

class EstructuraInstitucionalTests(TestCase):
    def setUp(self):
        self.user = models.User.objects.create_user(username="admin_sipad", password="Password123!")
        self.client.force_login(self.user)
        self.inst = models.Institucion.objects.create(nombre="Universidad Espíritu Santo", siglas="UEES")
        self.facultad = models.Facultad.objects.create(
            institucion=self.inst, codigo="FING", nombre="Facultad de Ingeniería"
        )
        self.carrera = models.Carrera.objects.create(
            facultad=self.facultad, codigo="ICOM", nombre="Ingeniería en Computación"
        )
        self.campus = models.Campus.objects.create(
            institucion=self.inst, codigo="SAMB", nombre="Campus Samborondón"
        )

    # --- Criterio 1: No permitir códigos duplicados ---
    def test_no_permite_codigo_duplicado_en_facultad(self):
        duplicada = models.Facultad(institucion=self.inst, codigo="fing", nombre="Otra Facultad")
        with self.assertRaises(ValidationError):
            duplicada.full_clean()

        with self.assertRaises(IntegrityError), models.transaction.atomic():
            models.Facultad.objects.create(institucion=self.inst, codigo="FING", nombre="Otra Facultad")

    def test_no_permite_codigo_duplicado_en_carrera(self):
        duplicada = models.Carrera(facultad=self.facultad, codigo="icom", nombre="Otra Carrera")
        with self.assertRaises(ValidationError):
            duplicada.full_clean()

        with self.assertRaises(IntegrityError), models.transaction.atomic():
            models.Carrera.objects.create(facultad=self.facultad, codigo="ICOM", nombre="Otra Carrera")

    def test_no_permite_codigo_duplicado_en_campus(self):
        duplicado = models.Campus.Campus(institucion=self.inst, codigo="samb", nombre="Otro Campus")
        with self.assertRaises(ValidationError):
            duplicado.full_clean()

        with self.assertRaises(IntegrityError), models.transaction.atomic():
            models.Campus.objects.create(institucion=self.inst, codigo="SAMB", nombre="Otro Campus")

    # --- Criterio 2: Bloquear eliminación de carrera con planes de estudio asociados ---
    def test_bloquea_eliminacion_de_carrera_con_plan_de_estudio(self):
        models.PlanEstudioEstudio.objects.create(carrera=self.carrera, codigo="MALLA-2026", nombre="Malla 2026")

        with self.assertRaises(ProtectedError):
            self.carrera.delete()

        # Verificar también a través de la vista de eliminación
        response = self.client.post(reverse("academico:carrera_delete", args=[self.carrera.pk]), follow=True)
        self.assertTrue(models.Carrera.objects.filter(pk=self.carrera.pk).exists())
        mensajes = [m.message for m in response.context["messages"]]
        self.assertTrue(any("planes de estudio asociados" in m for m in mensajes))

    def test_permite_eliminar_carrera_sin_planes_de_estudio(self):
        carrera_libre = models.Carrera.objects.create(
            facultad=self.facultad, codigo="ISOF", nombre="Ingeniería de Software"
        )
        response = self.client.post(reverse("academico:carrera_delete", args=[carrera_libre.pk]), follow=True)
        self.assertFalse(models.Carrera.objects.filter(pk=carrera_libre.pk).exists())
        mensajes = [m.message for m in response.context["messages"]]
        self.assertTrue(any("eliminada correctamente" in m for m in mensajes))