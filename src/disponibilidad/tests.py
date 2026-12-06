from datetime import time, timedelta

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from academico.models import Departamento, Docente, Facultad, Institucion, PeriodoAcademico
from auditoria.models import Auditoria

from .models import DisponibilidadDocente


class DisponibilidadDocenteHU07Tests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user(
            username="docente_test",
            email="Docente@uees.edu.ec",
        )
        cls.user.groups.add(Group.objects.get(name="Docente"))
        institucion = Institucion.objects.create(nombre="UEES")
        facultad = Facultad.objects.create(institucion=institucion, codigo="FING", nombre="Ingeniería")
        cls.departamento = Departamento.objects.create(facultad=facultad, nombre="Computación")
        cls.docente = Docente.objects.create(
            departamento=cls.departamento,
            cedula="0000000001",
            nombres="Carlos Mendoza",
            email="docente@uees.edu.ec",
            tipo_contrato="Tiempo completo",
            carga_maxima=20,
        )
        hoy = timezone.localdate()
        cls.periodo_vigente = PeriodoAcademico.objects.create(
            codigo="2027-1",
            fecha_inicio=hoy + timedelta(days=15),
            fecha_fin=hoy + timedelta(days=120),
            fecha_limite_disponibilidad=hoy,
        )
        cls.periodo_vencido = PeriodoAcademico.objects.create(
            codigo="2027-2",
            fecha_inicio=hoy + timedelta(days=30),
            fecha_fin=hoy + timedelta(days=160),
            fecha_limite_disponibilidad=hoy - timedelta(days=1),
        )

    def setUp(self):
        self.client.force_login(self.user)

    def datos_franja(self, **cambios):
        datos = {
            "periodo": self.periodo_vigente.pk,
            "dia_semana": 1,
            "hora_inicio": "10:00",
            "hora_fin": "12:00",
        }
        datos.update(cambios)
        return datos

    def test_rechaza_horas_invertidas(self):
        respuesta = self.client.post(
            reverse("disponibilidad:franja_crear"),
            self.datos_franja(hora_fin="08:00"),
        )
        self.assertContains(respuesta, "La hora de fin debe ser estrictamente mayor que la hora de inicio")
        self.assertFalse(DisponibilidadDocente.objects.exists())

    def test_rechaza_solapamiento_y_admite_franjas_contiguas(self):
        DisponibilidadDocente.objects.create(
            docente=self.docente, periodo=self.periodo_vigente, dia_semana=1,
            hora_inicio=time(8), hora_fin=time(11),
        )
        url = reverse("disponibilidad:franja_crear")
        respuesta = self.client.post(url, self.datos_franja())
        self.assertContains(respuesta, "La franja se solapa con un bloque ya registrado")
        self.assertEqual(DisponibilidadDocente.objects.count(), 1)

        respuesta = self.client.post(url, self.datos_franja(hora_inicio="11:00", hora_fin="13:00"), follow=True)
        self.assertContains(respuesta, "Franja de disponibilidad registrada correctamente")
        self.assertEqual(DisponibilidadDocente.objects.count(), 2)
        self.assertTrue(Auditoria.objects.filter(usuario=self.user, entidad="disponibilidad_docente", accion="CREAR").exists())

    def test_bloquea_cambios_despues_de_la_fecha_limite(self):
        franja = DisponibilidadDocente.objects.create(
            docente=self.docente, periodo=self.periodo_vencido, dia_semana=2,
            hora_inicio=time(14), hora_fin=time(16),
        )
        datos = self.datos_franja(periodo=self.periodo_vencido.pk)
        mensaje = "El plazo para registrar o modificar disponibilidad"
        self.assertContains(self.client.post(reverse("disponibilidad:franja_crear"), datos), mensaje)
        editar = reverse("disponibilidad:franja_editar", args=[franja.pk])
        self.assertContains(self.client.post(editar, datos, follow=True), mensaje)
        eliminar = reverse("disponibilidad:franja_eliminar", args=[franja.pk])
        self.assertContains(self.client.post(eliminar, follow=True), mensaje)
        franja.refresh_from_db()
        self.assertEqual(DisponibilidadDocente.objects.count(), 1)
        self.assertEqual(franja.hora_inicio, time(14))
        self.assertFalse(Auditoria.objects.exists())

    def test_permite_edicion_y_eliminacion_con_auditoria(self):
        franja = DisponibilidadDocente.objects.create(
            docente=self.docente, periodo=self.periodo_vigente, dia_semana=1,
            hora_inicio=time(10), hora_fin=time(12),
        )
        editar = reverse("disponibilidad:franja_editar", args=[franja.pk])
        self.assertContains(self.client.get(editar), 'value="10:00"')
        respuesta = self.client.post(editar, self.datos_franja(hora_fin="13:00"), follow=True)
        self.assertContains(respuesta, "Franja de disponibilidad actualizada correctamente")
        franja.refresh_from_db()
        self.assertEqual(franja.hora_fin, time(13))
        eliminar = reverse("disponibilidad:franja_eliminar", args=[franja.pk])
        self.assertEqual(self.client.get(eliminar).status_code, 405)
        self.assertContains(self.client.post(eliminar, follow=True), "Franja de disponibilidad eliminada correctamente")
        self.assertFalse(DisponibilidadDocente.objects.exists())
        self.assertCountEqual(
            Auditoria.objects.filter(usuario=self.user).values_list("accion", flat=True),
            ["MODIFICAR", "ELIMINAR"],
        )

    def test_impide_acceso_a_franjas_de_otro_docente(self):
        otro = Docente.objects.create(
            departamento=self.departamento, cedula="0000000002", nombres="Otra persona",
            email="otra@uees.edu.ec", tipo_contrato="Tiempo completo", carga_maxima=12,
        )
        franja = DisponibilidadDocente.objects.create(
            docente=otro, periodo=self.periodo_vigente, dia_semana=2,
            hora_inicio=time(14), hora_fin=time(16),
        )
        editar = reverse("disponibilidad:franja_editar", args=[franja.pk])
        eliminar = reverse("disponibilidad:franja_eliminar", args=[franja.pk])
        self.assertEqual(self.client.post(editar, self.datos_franja()).status_code, 404)
        self.assertEqual(self.client.post(eliminar).status_code, 404)
        self.assertTrue(DisponibilidadDocente.objects.filter(pk=franja.pk).exists())

    def test_no_asocia_usuario_con_correo_ambiguo(self):
        get_user_model().objects.create_user(username="otro", email=self.docente.email)
        respuesta = self.client.post(reverse("disponibilidad:franja_crear"), self.datos_franja(), follow=True)
        self.assertContains(respuesta, "Tu usuario no está asociado a un perfil docente autorizado.")
        self.assertFalse(DisponibilidadDocente.objects.exists())
