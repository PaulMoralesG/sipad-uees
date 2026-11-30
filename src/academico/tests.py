"""Pruebas del módulo académico: estructura institucional (HU03) y oferta académica (HU04)."""
import datetime

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse

from auditoria.models import Auditoria

from .models import (
    Carrera,
    Curso,
    Facultad,
    Institucion,
    PlanEstudio,
    PlanEstudioCurso,
    Campus,
    PeriodoAcademico,
)


class AcademicoTests(TestCase):
    """Pruebas generales del módulo académico."""

    def setUp(self):
        self.inst = Institucion.objects.create(nombre="UEES")
        self.fac = Facultad.objects.create(institucion=self.inst, codigo="FSI", nombre="Sistemas")

    def test_codigo_facultad_unico(self):
        """Verifica que el código de facultad sea único por institución."""
        with self.assertRaises(IntegrityError):
            Facultad.objects.create(institucion=self.inst, codigo="FSI", nombre="Otra")

    def test_periodo_fechas_validas(self):
        """Verifica que se rechacen fechas de período inválidas."""
        p = PeriodoAcademico(codigo="2026-2", fecha_inicio=datetime.date(2026, 12, 1), fecha_fin=datetime.date(2026, 9, 1))
        with self.assertRaises(ValidationError):
            p.full_clean()

    def test_horas_semanales_del_curso(self):
        """Verifica que las horas semanales sumen teoría, práctica y laboratorio."""
        c = Curso.objects.create(codigo="ISW2", nombre="Ingeniería de Software II", creditos=4,
                                        horas_teoria=2, horas_practica=1, horas_laboratorio=1)
        self.assertEqual(c.horas_semanales, 4)


class EstructuraInstitucionalHU03Tests(TestCase):
    """Pruebas de estructura institucional para la HU03."""

    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user(username="coordinador")
        cls.user.groups.add(Group.objects.get(name="Coordinador académico"))
        cls.institucion = Institucion.objects.create(nombre="UEES")
        cls.campus = Campus.objects.create(institucion=cls.institucion, nombre="Samborondón")
        cls.facultad = Facultad.objects.create(institucion=cls.institucion, codigo="FING", nombre="Ingeniería")
        cls.carrera = Carrera.objects.create(facultad=cls.facultad, codigo="ICOMP", nombre="Computación")

    def setUp(self):
        self.client.force_login(self.user)

    def test_rechaza_codigos_duplicados_en_facultad_y_carrera(self):
        """Verifica que no se permitan códigos duplicados en facultades y carreras."""
        casos = [
            ("facultad", {"institucion": self.institucion.pk, "codigo": "fing", "nombre": "Otra"}, Facultad),
            ("carrera", {"facultad": self.facultad.pk, "codigo": "icomp", "nombre": "Otra", "modalidad": "Presencial"}, Carrera),
        ]
        for entidad, datos, modelo in casos:
            with self.subTest(entidad=entidad):
                respuesta = self.client.post(reverse(f"academico:{entidad}_crear"), datos)
                self.assertContains(respuesta, "Ya existe un registro con el código")
                self.assertEqual(modelo.objects.count(), 1)

    def test_registra_edita_y_audita_campus(self):
        """Verifica el registro, edición y auditoría de un campus."""
        respuesta = self.client.post(
            reverse("academico:campus_crear"),
            {"institucion": self.institucion.pk, "nombre": "Campus Quito", "ciudad": "Quito"},
            follow=True,
        )
        self.assertContains(respuesta, "Campus Quito")
        campus = Campus.objects.get(nombre="Campus Quito")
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
        """Impide eliminar una carrera que tiene planes de estudio asociados."""
        plan = PlanEstudio.objects.create(carrera=self.carrera, codigo="P01", nombre="Malla 2026", anio_vigencia=2026)
        respuesta = self.client.post(reverse("academico:carrera_eliminar", args=[self.carrera.pk]), follow=True)
        self.assertContains(respuesta, "porque tiene 1 plan(es) de estudio asociado(s)")
        self.assertTrue(PlanEstudio.objects.filter(pk=plan.pk).exists())
        self.assertTrue(Carrera.objects.filter(pk=self.carrera.pk).exists())
        self.assertFalse(Auditoria.objects.filter(accion="ELIMINAR").exists())

    def test_admite_eliminar_carrera_sin_planes_solo_por_post(self):
        """Permite eliminar por POST una carrera que no tiene planes asociados."""
        url = reverse("academico:carrera_eliminar", args=[self.carrera.pk])
        self.assertEqual(self.client.get(url).status_code, 405)
        respuesta = self.client.post(url, follow=True)
        self.assertContains(respuesta, "eliminada correctamente")
        self.assertFalse(Carrera.objects.filter(pk=self.carrera.pk).exists())
        self.assertTrue(Auditoria.objects.filter(entidad="carrera", accion="ELIMINAR", usuario=self.user).exists())

    def test_usuario_sin_rol_no_puede_escribir(self):
        """Impide escribir a un usuario que no tiene el rol requerido."""
        usuario = get_user_model().objects.create_user(username="sin_rol")
        self.client.force_login(usuario)
        respuesta = self.client.post(reverse("academico:carrera_eliminar", args=[self.carrera.pk]))
        self.assertEqual(respuesta.status_code, 302)
        self.assertTrue(respuesta.url.startswith(reverse("login") + "?next="))
        self.assertTrue(Carrera.objects.filter(pk=self.carrera.pk).exists())


class PlanesYCursosHU04Tests(TestCase):
    """Pruebas de la relación entre cursos, planes de estudio y horas."""

    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user(username="coordinador_oferta")
        cls.user.groups.add(Group.objects.get(name="Coordinador académico"))
        institucion = Institucion.objects.create(nombre="UEES")
        facultad = Facultad.objects.create(institucion=institucion, codigo="FING", nombre="Ingeniería")
        cls.carrera = Carrera.objects.create(facultad=facultad, codigo="ICOMP", nombre="Computación")
        cls.plan = PlanEstudio.objects.create(carrera=cls.carrera, codigo="P01", nombre="Malla 2026", anio_vigencia=2026)
        cls.otro_plan = PlanEstudio.objects.create(carrera=cls.carrera, codigo="P02", nombre="Malla 2027", anio_vigencia=2027)

    def setUp(self):
        self.client.force_login(self.user)

    def datos_curso(self, **cambios):
        """Construye los datos válidos para crear o editar un curso."""
        datos = {
            "codigo": "COMP-101",
            "nombre": "Fundamentos de Programación",
            "creditos": 4,
            "horas_teoria": 2,
            "horas_practica": 1,
            "horas_laboratorio": 1,
            "activo": "on",
            "planes-TOTAL_FORMS": 2,
            "planes-INITIAL_FORMS": 0,
            "planes-0-plan_estudio": self.plan.pk,
            "planes-0-nivel": 1,
            "planes-1-plan_estudio": self.otro_plan.pk,
            "planes-1-nivel": 2,
        }
        datos.update(cambios)
        return datos

    def test_persiste_horas_y_varios_planes_y_permite_retirar_un_vinculo(self):
        """Verifica la persistencia de horas y vínculos con planes de estudio."""
        respuesta = self.client.post(reverse("academico:curso_crear"), self.datos_curso(), follow=True)
        self.assertContains(respuesta, "2T / 1P / 1L")
        curso = Curso.objects.get(codigo="COMP-101")
        self.assertEqual(curso.horas_semanales, 4)
        vinculos = list(curso.asignaciones_plan.order_by("pk"))
        self.assertEqual([(v.plan_estudio_id, v.nivel) for v in vinculos], [(self.plan.pk, 1), (self.otro_plan.pk, 2)])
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
        self.assertEqual(curso.planes_estudio.get(), self.otro_plan)
        lista = reverse("academico:oferta_index")
        self.assertNotContains(self.client.get(lista, {"tab": "cursos", "plan": self.plan.pk}), curso.nombre)
        self.assertContains(self.client.get(lista, {"tab": "cursos", "plan": self.otro_plan.pk}), curso.nombre)

    def test_rechaza_codigo_duplicado_de_plan_y_curso(self):
        """Rechaza códigos duplicados en planes de estudio y cursos."""
        respuesta = self.client.post(
            reverse("academico:plan_crear"),
            {"carrera": self.carrera.pk, "codigo": "p01", "nombre": "Otra malla", "anio_vigencia": 2027, "activo": "on"},
        )
        self.assertContains(respuesta, "Ya existe un registro con el código")
        self.client.post(reverse("academico:curso_crear"), self.datos_curso())
        respuesta = self.client.post(reverse("academico:curso_crear"), self.datos_curso(codigo="comp-101"))
        self.assertContains(respuesta, "Ya existe un registro con el código")
        self.assertEqual(Curso.objects.count(), 1)

    def test_rechaza_nivel_invalido_horas_y_vinculo_duplicado(self):
        """Rechaza niveles, horas y vínculos duplicados inválidos."""
        url = reverse("academico:curso_crear")
        respuesta = self.client.post(url, self.datos_curso(**{"planes-0-nivel": 0}))
        self.assertEqual(respuesta.status_code, 200)
        self.assertTrue(respuesta.context["vinculos"].forms[0].errors["nivel"])
        respuesta = self.client.post(url, self.datos_curso(horas_teoria=0, horas_practica=0, horas_laboratorio=0))
        self.assertContains(respuesta, "debe ser mayor a 0")
        respuesta = self.client.post(url, self.datos_curso(horas_teoria=-1))
        self.assertIn("horas_teoria", respuesta.context["form"].errors)
        respuesta = self.client.post(url, self.datos_curso(**{"planes-1-plan_estudio": self.plan.pk}))
        self.assertTrue(respuesta.context["vinculos"].non_form_errors())
        self.assertFalse(Curso.objects.exists())

    def test_protege_plan_y_curso_vinculados_y_admite_eliminar_sin_vinculos(self):
        """Protege objetos vinculados y permite eliminarlos tras desvincularlos."""
        self.client.post(reverse("academico:curso_crear"), self.datos_curso())
        curso = Curso.objects.get()
        url_plan = reverse("academico:plan_eliminar", args=[self.plan.pk])
        url_curso = reverse("academico:curso_eliminar", args=[curso.pk])
        respuesta = self.client.post(url_plan, follow=True)
        self.assertContains(respuesta, "porque tiene 1 curso(s) asociado(s)")
        self.client.post(url_curso)
        self.assertTrue(Curso.objects.filter(pk=curso.pk).exists())
        self.assertTrue(PlanEstudio.objects.filter(pk=self.plan.pk).exists())

        curso.asignaciones_plan.all().delete()
        self.assertContains(self.client.post(url_curso, follow=True), "eliminado correctamente")
        self.assertContains(self.client.post(url_plan, follow=True), "eliminado correctamente")
        self.assertFalse(Curso.objects.filter(pk=curso.pk).exists())
        self.assertFalse(PlanEstudio.objects.filter(pk=self.plan.pk).exists())


class PlanesYCursosTests(TestCase):
    """Pruebas de la relación entre planes de estudio y cursos."""

    def setUp(self):
        self.user = get_user_model().objects.create_user(username="coord_uees", password="Password123!")
        self.client.force_login(self.user)
        inst = Institucion.objects.create(nombre="Universidad Espíritu Santo")
        fac = Facultad.objects.create(institucion=inst, codigo="FING", nombre="Facultad de Ingeniería")
        self.carrera_icom = Carrera.objects.create(facultad=fac, codigo="ICOM", nombre="Ingeniería en Computación")
        self.carrera_isof = Carrera.objects.create(facultad=fac, codigo="ISOF", nombre="Ingeniería de Software")

        self.plan_icom = PlanEstudio.objects.create(
            carrera=self.carrera_icom, codigo="MALLA-ICOM-26", nombre="Malla Computación 2026"
        )
        self.plan_isof = PlanEstudio.objects.create(
            carrera=self.carrera_isof, codigo="MALLA-ISOF-26", nombre="Malla Software 2026"
        )

    # --- Criterio 1: Horas de teoría, práctica y laboratorio por curso ---
    def test_registro_horas_teoria_practica_laboratorio(self):
        """Verifica el registro y el total de horas de un curso."""
        curso = Curso.objects.create(
            codigo="MAT101",
            nombre="Cálculo Diferencial",
            horas_teoria=3,
            horas_practica=1,
            horas_laboratorio=1,
        )
        curso.full_clean()
        self.assertEqual(curso.horas_teoria, 3)
        self.assertEqual(curso.horas_practica, 1)
        self.assertEqual(curso.horas_laboratorio, 1)
        self.assertEqual(curso.total_horas, 5)

    def test_rechaza_curso_con_cero_horas_totales(self):
        """Verifica que se rechace un curso sin horas totales."""
        curso_sin_horas = Curso(
            codigo="VAC001",
            nombre="Curso Sin Carga",
            horas_teoria=0,
            horas_practica=0,
            horas_laboratorio=0,
        )
        with self.assertRaises(ValidationError):
            curso_sin_horas.full_clean()

    # --- Criterio 2: Un curso asociado a varios planes de estudio ---
    def test_curso_asociado_a_multiples_planes_de_estudio(self):
        """Verifica que un curso pueda asociarse a varios planes de estudio."""
        curso_comun = Curso.objects.create(
            codigo="PRG101",
            nombre="Programación I",
            horas_teoria=2,
            horas_practica=0,
            horas_laboratorio=2,
        )
        PlanEstudioCurso.objects.create(plan_estudio=self.plan_icom, curso=curso_comun, nivel=1)
        PlanEstudioCurso.objects.create(plan_estudio=self.plan_isof, curso=curso_comun, nivel=1)

        self.assertEqual(curso_comun.planes_estudio.count(), 2)
        self.assertIn(self.plan_icom, curso_comun.planes_estudio.all())
        self.assertIn(self.plan_isof, curso_comun.planes_estudio.all())

    def test_impide_duplicar_mismo_curso_en_el_mismo_plan(self):
        """Verifica que no se pueda agregar el mismo curso dos veces al mismo plan."""
        curso = Curso.objects.create(codigo="BDD201", nombre="Bases de Datos", horas_teoria=2, horas_laboratorio=2)
        PlanEstudioCurso.objects.create(plan_estudio=self.plan_icom, curso=curso, nivel=3)

        with self.assertRaises(IntegrityError), transaction.atomic():
            PlanEstudioCurso.objects.create(plan_estudio=self.plan_icom, curso=curso, nivel=4)

class RutasPlanesYCursosRegresionTests(TestCase):
    """Regresión: rutas /academico/planes/ y /academico/cursos/ (antes daban 500 o no exigían rol)."""

    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user(username="coord_rutas")
        cls.user.groups.add(Group.objects.get(name="Coordinador académico"))
        institucion = Institucion.objects.create(nombre="UEES")
        facultad = Facultad.objects.create(institucion=institucion, codigo="FING", nombre="Ingeniería")
        carrera = Carrera.objects.create(facultad=facultad, codigo="ICOMP", nombre="Computación")
        cls.plan = PlanEstudio.objects.create(carrera=carrera, codigo="P01", nombre="Malla 2026")
        cls.curso = Curso.objects.create(codigo="PRG101", nombre="Programación I", horas_teoria=2)
        cls.vinculo = PlanEstudioCurso.objects.create(plan_estudio=cls.plan, curso=cls.curso, nivel=1)

    def test_pantallas_de_planes_y_cursos_responden_con_rol(self):
        """Las pantallas de listas, detalle y formularios cargan sin error para el coordinador."""
        self.client.force_login(self.user)
        urls = [
            reverse("academico:plan_list"),
            reverse("academico:plan_create"),
            reverse("academico:plan_detail", args=[self.plan.pk]),
            reverse("academico:plan_update", args=[self.plan.pk]),
            reverse("academico:curso_list"),
            reverse("academico:curso_create"),
            reverse("academico:curso_update", args=[self.curso.pk]),
            reverse("academico:oferta_index") + "?tab=cursos",
        ]
        for url in urls:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 200)

    def test_usuario_sin_rol_no_ve_listas_ni_desvincula(self):
        """Un usuario sin rol no accede a las listas ni puede desvincular cursos."""
        self.client.force_login(get_user_model().objects.create_user(username="sin_rol"))
        self.assertEqual(self.client.get(reverse("academico:plan_list")).status_code, 403)
        url = reverse("academico:plan_desvincular_curso", args=[self.plan.pk, self.vinculo.pk])
        self.client.post(url)
        self.assertTrue(PlanEstudioCurso.objects.filter(pk=self.vinculo.pk).exists())

    def test_anonimo_no_puede_desvincular(self):
        """Sin sesión iniciada no se puede borrar un vínculo plan-curso."""
        url = reverse("academico:plan_desvincular_curso", args=[self.plan.pk, self.vinculo.pk])
        respuesta = self.client.post(url)
        self.assertEqual(respuesta.status_code, 302)
        self.assertTrue(PlanEstudioCurso.objects.filter(pk=self.vinculo.pk).exists())

    def test_coordinador_desvincula_solo_por_post_y_audita(self):
        """El coordinador desvincula por POST y queda registro en la bitácora."""
        self.client.force_login(self.user)
        url = reverse("academico:plan_desvincular_curso", args=[self.plan.pk, self.vinculo.pk])
        self.assertEqual(self.client.get(url).status_code, 405)
        self.client.post(url)
        self.assertFalse(PlanEstudioCurso.objects.filter(pk=self.vinculo.pk).exists())
        self.assertTrue(Auditoria.objects.filter(entidad="plan_estudio", usuario=self.user).exists())

    def test_nivel_cero_es_invalido_en_el_modelo(self):
        """El nivel en la malla debe ser al menos 1."""
        vinculo = PlanEstudioCurso(plan_estudio=self.plan, curso=Curso(codigo="X", nombre="X", horas_teoria=1), nivel=0)
        with self.assertRaises(ValidationError) as ctx:
            vinculo.clean_fields(exclude=["curso"])
        self.assertIn("nivel", ctx.exception.message_dict)
