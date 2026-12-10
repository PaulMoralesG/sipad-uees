"""Alta de la ficha de estudiante desde Usuarios y roles (HU14 / SIPAD-153)."""
from django.contrib.auth.models import Group, User
from django.test import TestCase
from django.urls import reverse

from academico.models import Carrera, Facultad, Institucion, PlanEstudio, PlanEstudioCurso, Curso
from auditoria.models import Auditoria
from seguridad.models import FichaEstudiante


class FichaEstudianteTests(TestCase):
    def setUp(self):
        institucion = Institucion.objects.create(nombre="UEES")
        facultad = Facultad.objects.create(institucion=institucion, codigo="FSI", nombre="Sistemas")
        self.software = Carrera.objects.create(facultad=facultad, codigo="ISW", nombre="Software")
        self.datos = Carrera.objects.create(facultad=facultad, codigo="ICD", nombre="Ciencia de Datos")
        plan = PlanEstudio.objects.create(carrera=self.software, codigo="PSW", anio_vigencia=2026)
        for codigo, nivel in (("ISW101", 1), ("ISW301", 3)):
            curso = Curso.objects.create(codigo=codigo, nombre=codigo, creditos=4, horas_teoria=4)
            PlanEstudioCurso.objects.create(plan=plan, curso=curso, nivel=nivel)

        self.admin = User.objects.create_user("admin.ficha")
        self.admin.groups.add(Group.objects.get(name="Administrador"))
        self.estudiante = User.objects.create_user("est.ficha")
        self.estudiante.groups.add(Group.objects.get(name="Estudiante"))
        self.url = reverse("ficha_estudiante", args=[self.estudiante.pk])
        self.client.force_login(self.admin)

    def test_la_lista_ofrece_la_ficha_solo_a_estudiantes_y_muestra_carrera_y_nivel(self):
        otro = User.objects.create_user("docente.ficha")
        otro.groups.add(Group.objects.get(name="Docente"))

        sin_ficha = self.client.get(reverse("usuarios"))
        self.assertContains(sin_ficha, f'href="{self.url}"')
        self.assertNotContains(sin_ficha, reverse("ficha_estudiante", args=[otro.pk]))
        self.assertContains(sin_ficha, "Sin ficha de estudiante")

        FichaEstudiante.objects.create(usuario=self.estudiante, carrera=self.software, nivel=3)
        self.assertContains(self.client.get(reverse("usuarios")), "Software · Nivel 3")

    def test_registra_modifica_y_quita_la_ficha_con_bitacora(self):
        creada = self.client.post(self.url, {"carrera": self.software.pk, "nivel": 1}, follow=True)
        self.assertContains(creada, "Ficha de estudiante de est.ficha guardada.")
        ficha = FichaEstudiante.objects.get(usuario=self.estudiante)
        self.assertEqual((ficha.carrera, ficha.nivel), (self.software, 1))

        self.client.post(self.url, {"carrera": self.software.pk, "nivel": 3})
        ficha.refresh_from_db()
        self.assertEqual(ficha.nivel, 3)

        self.client.post(self.url, {"carrera": "", "nivel": ""})
        self.assertFalse(FichaEstudiante.objects.filter(usuario=self.estudiante).exists())

        registros = list(
            Auditoria.objects.filter(entidad="ficha_estudiante").order_by("id").values_list("accion", "detalle")
        )
        self.assertEqual([accion for accion, _ in registros], ["CREAR", "MODIFICAR", "ELIMINAR"])
        self.assertIn("Antes: Software, nivel 1. Después: Software, nivel 3.", registros[1][1])

    def test_guardar_sin_cambios_no_escribe_en_la_bitacora(self):
        FichaEstudiante.objects.create(usuario=self.estudiante, carrera=self.software, nivel=1)
        self.client.post(self.url, {"carrera": self.software.pk, "nivel": 1})
        self.assertFalse(Auditoria.objects.filter(entidad="ficha_estudiante").exists())

    def test_rechaza_un_nivel_que_no_existe_en_la_carrera(self):
        respuesta = self.client.post(self.url, {"carrera": self.software.pk, "nivel": 2})
        self.assertContains(respuesta, "El nivel 2 no existe en los planes de estudio de Software. Niveles disponibles: 1, 3.")

        sin_plan = self.client.post(self.url, {"carrera": self.datos.pk, "nivel": 1})
        self.assertContains(sin_plan, "Niveles disponibles: ninguno.")
        self.assertFalse(FichaEstudiante.objects.exists())

    def test_exige_carrera_y_nivel_juntos(self):
        sin_nivel = self.client.post(self.url, {"carrera": self.software.pk, "nivel": ""})
        sin_carrera = self.client.post(self.url, {"carrera": "", "nivel": 1})
        self.assertContains(sin_nivel, "Indica el nivel del estudiante.")
        self.assertContains(sin_carrera, "Elige la carrera del estudiante.")
        self.assertFalse(FichaEstudiante.objects.exists())

    def test_avisa_si_la_cuenta_no_tiene_el_rol_estudiante(self):
        otro = User.objects.create_user("sin.rol.ficha")
        respuesta = self.client.get(reverse("ficha_estudiante", args=[otro.pk]))
        self.assertContains(respuesta, "Esta cuenta no tiene el rol Estudiante.")
        self.assertNotContains(self.client.get(self.url), "Esta cuenta no tiene el rol Estudiante.")

    def test_solo_administracion_gestiona_la_ficha(self):
        for rol in ("Coordinador académico", "Estudiante"):
            with self.subTest(rol=rol):
                usuario = User.objects.create_user(f"u.{rol.split()[0]}")
                usuario.groups.add(Group.objects.get(name=rol))
                self.client.force_login(usuario)
                self.assertEqual(self.client.get(self.url).status_code, 403)
                self.assertEqual(self.client.post(self.url, {"carrera": self.software.pk, "nivel": 1}).status_code, 403)
        self.assertFalse(FichaEstudiante.objects.exists())
