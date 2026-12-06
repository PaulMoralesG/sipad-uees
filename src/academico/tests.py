import datetime

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.db.models.deletion import ProtectedError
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
        self.assertEqual(c.total_horas, 4)

    def test_rechaza_curso_sin_horas_en_modelo_y_base_de_datos(self):
        curso = models.Curso(codigo="SIN-HORAS", nombre="Curso sin horas", creditos=2)
        with self.assertRaisesMessage(ValidationError, "debe ser mayor a 0"):
            curso.full_clean()
        with self.assertRaises(IntegrityError), transaction.atomic():
            curso.save()


class CursoTipoUsoTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.curso = models.Curso.objects.create(codigo="QA-RF10", nombre="Curso de prueba", creditos=2, horas_teoria=2)
        cls.teoria = models.TipoUso.objects.get(nombre="Teoría")
        cls.laboratorio = models.TipoUso.objects.get(nombre="Laboratorio de cómputo")

    def test_curso_admite_varios_tipos_de_uso(self):
        self.assertFalse(self.curso.tipos_uso_admitidos.exists())
        self.curso.tipos_uso_admitidos.add(self.teoria, self.laboratorio)

        self.assertCountEqual(self.curso.tipos_uso_admitidos.all(), [self.teoria, self.laboratorio])
        self.assertEqual(self.teoria.cursos.get(), self.curso)

    def test_relacion_curso_tipo_uso_es_unica(self):
        models.CursoTipoUso.objects.create(curso=self.curso, tipo_uso=self.teoria)

        with self.assertRaises(IntegrityError), transaction.atomic():
            models.CursoTipoUso.objects.create(curso=self.curso, tipo_uso=self.teoria)

    def test_tipo_uso_asignado_esta_protegido(self):
        self.curso.tipos_uso_admitidos.add(self.teoria)

        with self.assertRaises(ProtectedError):
            self.teoria.delete()

        self.curso.delete()
        self.assertFalse(models.CursoTipoUso.objects.exists())
        self.assertTrue(models.TipoUso.objects.filter(pk=self.teoria.pk).exists())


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

    def test_rechaza_codigos_duplicados_sin_distinguir_mayusculas_en_base(self):
        for original in (self.campus, self.facultad, self.carrera):
            modelo = type(original)
            datos = {"codigo": original.codigo.lower(), "nombre": "Registro alternativo"}
            if modelo is models.Carrera:
                datos["facultad"] = self.facultad
            else:
                datos["institucion"] = self.institucion
            with self.subTest(modelo=modelo.__name__), self.assertRaises(IntegrityError), transaction.atomic():
                modelo.objects.create(**datos)

    def test_rechaza_codigo_de_campus_repetido_en_formulario(self):
        datos = {"institucion": self.institucion.pk, "codigo": self.campus.codigo.lower(), "nombre": "Otra sede"}
        respuesta = self.client.post(reverse("academico:campus_crear"), datos)
        self.assertContains(respuesta, "Ya existe un registro con el código")
        self.assertFalse(models.Campus.objects.filter(nombre="Otra sede").exists())

    def test_registra_edita_y_audita_campus(self):
        respuesta = self.client.post(
            reverse("academico:campus_crear"),
            {"institucion": self.institucion.pk, "codigo": "uio", "nombre": "Campus Quito", "ciudad": "Quito"},
            follow=True,
        )
        self.assertContains(respuesta, "Campus Quito")
        campus = models.Campus.objects.get(nombre="Campus Quito")
        respuesta = self.client.post(
            reverse("academico:campus_editar", args=[campus.pk]),
            {"institucion": self.institucion.pk, "codigo": campus.codigo, "nombre": "Campus Centro", "ciudad": "Quito"},
            follow=True,
        )
        self.assertContains(respuesta, "Campus Centro")
        campus.refresh_from_db()
        self.assertEqual(campus.nombre, "Campus Centro")
        self.assertEqual(campus.codigo, "UIO")
        self.assertEqual(campus.ciudad, "Quito")
        self.assertContains(self.client.get(reverse("academico:estructura_index"), {"tab": "campus", "q": "uio"}), "Campus Centro")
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
        self.assertContains(respuesta, "Total h/sem")
        self.assertContains(respuesta, "<td><strong>4</strong></td>", html=True)
        curso = models.Curso.objects.get(codigo="COMP-101")
        self.assertTrue(curso.activo)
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
        self.assertContains(respuesta, "<td><strong>5</strong></td>", html=True)
        curso.refresh_from_db()
        self.assertEqual(curso.horas_semanales, 5)
        self.assertEqual(curso.planes.get(), self.otro_plan)
        lista = reverse("academico:oferta_index")
        self.assertNotContains(self.client.get(lista, {"tab": "cursos", "plan": self.plan.pk}), curso.nombre)
        self.assertContains(self.client.get(lista, {"tab": "cursos", "plan": self.otro_plan.pk}), curso.nombre)

    def test_registra_y_edita_el_estado_del_curso(self):
        self.client.post(reverse("academico:curso_crear"), self.datos_curso(activo="False"))
        curso = models.Curso.objects.get()
        self.assertFalse(curso.activo)
        url = reverse("academico:curso_editar", args=[curso.pk])
        self.assertContains(self.client.get(url), '<option value="False" selected>Inactivo</option>', html=True)
        vinculos = list(curso.planestudiocurso_set.order_by("pk"))
        edicion = {"planes-INITIAL_FORMS": 2, "planes-0-id": vinculos[0].pk, "planes-1-id": vinculos[1].pk}
        self.assertEqual(self.client.post(url, self.datos_curso(**edicion)).status_code, 302)
        curso.refresh_from_db()
        self.assertFalse(curso.activo)
        self.assertEqual(self.client.post(url, self.datos_curso(activo="True", **edicion)).status_code, 302)
        curso.refresh_from_db()
        self.assertTrue(curso.activo)

    def test_detalle_gestiona_vinculos_sin_duplicar_y_registra_auditoria(self):
        curso = models.Curso.objects.create(codigo="COMP-101", nombre="Programación", creditos=4, horas_teoria=2)
        url = reverse("academico:plan_detail", args=[self.plan.pk])
        lista = reverse("academico:oferta_index")
        self.assertContains(self.client.get(lista), f'href="{url}"')
        self.assertContains(self.client.post(url, {"curso": curso.pk, "nivel": 0}), "mayor o igual a 1")
        datos = {"curso": curso.pk, "nivel": 2}
        self.assertContains(self.client.post(url, datos, follow=True), "Optativo")
        enlace = self.plan.planestudiocurso_set.get()
        self.assertEqual(enlace.nivel, 2)
        self.assertFalse(enlace.obligatorio)
        otra_url = reverse("academico:plan_detail", args=[self.otro_plan.pk])
        self.assertContains(self.client.post(otra_url, {**datos, "obligatorio": "on"}, follow=True), "Obligatorio")
        self.assertContains(self.client.post(url, {**datos, "nivel": 3}), "ya pertenece a este plan")
        with self.assertRaises(IntegrityError), transaction.atomic():
            models.PlanEstudioCurso.objects.create(plan=self.plan, curso=curso, nivel=3)

        retiro = reverse("academico:plan_desvincular_curso", args=[self.plan.pk, enlace.pk])
        self.assertEqual(self.client.get(retiro).status_code, 405)
        retiro_otro_plan = reverse("academico:plan_desvincular_curso", args=[self.otro_plan.pk, enlace.pk])
        self.assertEqual(self.client.post(retiro_otro_plan).status_code, 404)
        self.assertContains(self.client.post(retiro, follow=True), "Curso desvinculado")
        self.assertEqual(curso.planes.get(), self.otro_plan)
        acciones = Auditoria.objects.filter(
            entidad="plan_estudio_curso", detalle__startswith=f"Registro {enlace.pk}. "
        ).values_list("accion", flat=True)
        self.assertCountEqual(acciones, ["CREAR", "ELIMINAR"])

    def test_detalle_requiere_rol_de_gestion_academica(self):
        self.client.force_login(get_user_model().objects.create_user(username="usuario_sin_rol"))
        url = reverse("academico:plan_detail", args=[self.plan.pk])
        self.assertEqual(self.client.get(url).status_code, 302)
        self.assertEqual(self.client.post(url).status_code, 302)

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
