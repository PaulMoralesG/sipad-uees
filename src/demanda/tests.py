"""Pruebas unitarias y de integración para Demanda Académica (HU09 / SIPAD-31)."""
import datetime as dt

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse

from academico.models import (
    Campus,
    Carrera,
    Curso,
    Departamento,
    Docente,
    Facultad,
    Institucion,
    Jornada,
    PeriodoAcademico,
    Recurso,
    TipoUso,
)
from auditoria.models import Auditoria
from horarios.models import AsignacionHorario, Horario

from .models import Demanda, Paralelo
from .services import registrar_demanda_con_paralelos


class DemandaAcademicaHU09Tests(TestCase):
    """Valida registro de demanda, generación de paralelos y reglas de negocio de HU09."""

    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user(username="coord_demanda")
        cls.user.groups.add(Group.objects.get(name="Coordinador académico"))

        cls.institucion = Institucion.objects.create(nombre="UEES")
        cls.facultad = Facultad.objects.create(institucion=cls.institucion, codigo="FING", nombre="Ingeniería")
        cls.departamento = Departamento.objects.create(facultad=cls.facultad, nombre="Computación")
        cls.carrera = Carrera.objects.create(facultad=cls.facultad, codigo="ICOMP", nombre="Ingeniería en Computación")
        cls.campus = Campus.objects.create(institucion=cls.institucion, nombre="Samborondón")
        cls.jornada = Jornada.objects.create(
            nombre="Matutina", hora_inicio=dt.time(7, 0), hora_fin=dt.time(13, 0)
        )
        cls.periodo = PeriodoAcademico.objects.create(
            codigo="2027-1",
            fecha_inicio=dt.date(2027, 4, 5),
            fecha_fin=dt.date(2027, 8, 20),
        )
        cls.curso = Curso.objects.create(
            codigo="BDD201",
            nombre="Bases de Datos II",
            creditos=4,
            horas_teoria=2,
            horas_practica=0,
            horas_laboratorio=2,
        )

    def setUp(self):
        self.client.force_login(self.user)

    def datos_demanda(self, **cambios):
        datos = {
            "periodo": self.periodo.pk,
            "curso": self.curso.pk,
            "carrera": self.carrera.pk,
            "jornada": self.jornada.pk,
            "campus": self.campus.pk,
            "num_paralelos": 3,
            "cupo": 30,
        }
        datos.update(cambios)
        return datos

    def test_registra_demanda_y_genera_paralelos_correspondientes(self):
        """Crea la demanda por período, curso, carrera, jornada y campus y genera P01..P03."""
        respuesta = self.client.post(reverse("demanda:demanda_crear"), self.datos_demanda(), follow=True)
        self.assertContains(respuesta, "Demanda registrada para")
        self.assertEqual(Demanda.objects.count(), 1)

        demanda = Demanda.objects.get()
        self.assertEqual(demanda.num_paralelos, 3)
        self.assertEqual(demanda.cupo, 30)

        paralelos = list(demanda.paralelos.order_by("codigo"))
        self.assertEqual([p.codigo for p in paralelos], ["P01", "P02", "P03"])
        self.assertEqual([p.cupo for p in paralelos], [30, 30, 30])
        self.assertTrue(
            Auditoria.objects.filter(usuario=self.user, entidad="demanda", accion="CREAR").exists()
        )

    def test_rechaza_num_paralelos_y_cupo_menores_o_iguales_a_cero(self):
        """Valida en vista, servicio y modelo que número de paralelos y cupo sean > 0."""
        url = reverse("demanda:demanda_crear")

        for campo, valor_invalido in [
            ("num_paralelos", 0),
            ("num_paralelos", -2),
            ("cupo", 0),
            ("cupo", -15),
        ]:
            with self.subTest(campo=campo, valor=valor_invalido):
                respuesta = self.client.post(url, self.datos_demanda(**{campo: valor_invalido}))
                self.assertEqual(respuesta.status_code, 200)
                self.assertIn(campo, respuesta.context["form"].errors)
                self.assertFalse(Demanda.objects.exists())

        with self.assertRaises(ValidationError):
            registrar_demanda_con_paralelos(
                periodo=self.periodo,
                curso=self.curso,
                carrera=self.carrera,
                jornada=self.jornada,
                campus=self.campus,
                num_paralelos=0,
                cupo=25,
            )

        with self.assertRaises(ValidationError):
            registrar_demanda_con_paralelos(
                periodo=self.periodo,
                curso=self.curso,
                carrera=self.carrera,
                jornada=self.jornada,
                campus=self.campus,
                num_paralelos=2,
                cupo=0,
            )

    def test_impide_demanda_duplicada_para_misma_combinacion(self):
        """No permite registrar dos demandas para el mismo período, curso, carrera, jornada y campus."""
        self.client.post(reverse("demanda:demanda_crear"), self.datos_demanda())
        respuesta = self.client.post(reverse("demanda:demanda_crear"), self.datos_demanda(num_paralelos=2, cupo=25))
        self.assertEqual(respuesta.status_code, 200)
        self.assertTrue(respuesta.context["form"].non_field_errors())
        self.assertEqual(Demanda.objects.count(), 1)

        with self.assertRaises(IntegrityError), transaction.atomic():
            Demanda.objects.create(
                periodo=self.periodo,
                curso=self.curso,
                carrera=self.carrera,
                jornada=self.jornada,
                campus=self.campus,
                num_paralelos=1,
                cupo=20,
            )

    def test_edicion_sincroniza_paralelos_y_cupos(self):
        """Al editar demanda, incrementa/reduce paralelos y actualiza el cupo de cada paralelo."""
        demanda = registrar_demanda_con_paralelos(
            periodo=self.periodo,
            curso=self.curso,
            carrera=self.carrera,
            jornada=self.jornada,
            campus=self.campus,
            num_paralelos=2,
            cupo=25,
        )
        url_editar = reverse("demanda:demanda_editar", args=[demanda.pk])

        # Ampliar de 2 a 4 paralelos y cambiar cupo a 35
        self.client.post(url_editar, self.datos_demanda(num_paralelos=4, cupo=35), follow=True)
        demanda.refresh_from_db()
        self.assertEqual(list(demanda.paralelos.values_list("codigo", flat=True)), ["P01", "P02", "P03", "P04"])
        self.assertEqual(list(demanda.paralelos.values_list("cupo", flat=True)), [35, 35, 35, 35])

        # Reducir de 4 a 2 paralelos
        self.client.post(url_editar, self.datos_demanda(num_paralelos=2, cupo=28), follow=True)
        demanda.refresh_from_db()
        self.assertEqual(list(demanda.paralelos.values_list("codigo", flat=True)), ["P01", "P02"])
        self.assertEqual(list(demanda.paralelos.values_list("cupo", flat=True)), [28, 28])

    def test_editar_sin_cambiar_cupo_conserva_los_cupos_de_paralelos_consolidados(self):
        datos = self.datos_demanda(num_paralelos=2, cupo=20)
        self.client.post(reverse("demanda:demanda_crear"), datos)
        demanda = Demanda.objects.get()
        demanda.paralelos.filter(codigo="P02").update(cupo=30)

        editar = reverse("demanda:demanda_editar", args=[demanda.pk])
        respuesta = self.client.post(editar, datos)
        self.assertEqual(respuesta.status_code, 302)
        self.assertEqual(list(demanda.paralelos.values_list("cupo", flat=True)), [20, 30])
        self.assertContains(self.client.get(reverse("demanda:index")), "50 cupos")

        datos["cupo"] = 25
        self.assertEqual(self.client.post(editar, datos).status_code, 302)
        self.assertEqual(list(demanda.paralelos.values_list("cupo", flat=True)), [25, 25])

    def test_bloquea_eliminacion_si_paralelo_tiene_horario_asignado(self):
        """Impide eliminar demanda si alguno de sus paralelos ya tiene bloque en Horario."""
        demanda = registrar_demanda_con_paralelos(
            periodo=self.periodo,
            curso=self.curso,
            carrera=self.carrera,
            jornada=self.jornada,
            campus=self.campus,
            num_paralelos=1,
            cupo=30,
        )
        paralelo = demanda.paralelos.first()
        docente = Docente.objects.create(
            departamento=self.departamento,
            cedula="0912345678",
            nombres="Ana Gómez",
            email="agomez@uees.edu.ec",
            tipo_contrato="Tiempo completo",
            carga_maxima=20,
        )
        tipo_uso = TipoUso.objects.create(nombre="Aula")
        recurso = Recurso.objects.create(campus=self.campus, codigo="A-101", capacidad=35)
        recurso.tipos_uso.add(tipo_uso)
        horario = Horario.objects.create(periodo=self.periodo, carrera=self.carrera, version=1)
        AsignacionHorario.objects.create(
            horario=horario,
            paralelo=paralelo,
            docente=docente,
            recurso=recurso,
            dia_semana=1,
            hora_inicio=dt.time(8, 0),
            hora_fin=dt.time(10, 0),
        )

        url_eliminar = reverse("demanda:demanda_eliminar", args=[demanda.pk])
        self.assertEqual(self.client.get(url_eliminar).status_code, 405)
        respuesta = self.client.post(url_eliminar, follow=True)
        self.assertContains(respuesta, "ya tienen horarios asignados")
        self.assertTrue(Demanda.objects.filter(pk=demanda.pk).exists())
        self.assertTrue(Paralelo.objects.filter(pk=paralelo.pk).exists())

    def test_usuario_sin_rol_autorizado_no_accede_a_demanda(self):
        """Impide acceso a usuarios sin rol de Coordinador académico, Director de carrera o Administrador."""
        usuario_docente = get_user_model().objects.create_user(username="solo_docente")
        usuario_docente.groups.add(Group.objects.get(name="Docente"))
        self.client.force_login(usuario_docente)

        respuesta = self.client.get(reverse("demanda:index"))
        self.assertEqual(respuesta.status_code, 302)
