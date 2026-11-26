from datetime import date, time, timedelta
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from academico.models import Docente, PeriodoAcademico
from .models import DisponibilidadDocente

User = get_user_model()


class DisponibilidadDocenteHU07Tests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="docente_test",
            email="docente@uees.edu.ec",
            password="Password123!",
        )
        self.docente = Docente.objects.create(
            usuario=self.user,
            codigo="DOC-01",
            nombres="Carlos",
            apellidos="Mendoza",
            correo="docente@uees.edu.ec",
            activo=True,
        )
        hoy = timezone.localdate()
        self.periodo_vigente = PeriodoAcademico.objects.create(
            codigo="2026-S2",
            nombre="Ordinario II 2026",
            fecha_inicio=hoy + timedelta(days=10),
            fecha_fin=hoy + timedelta(days=120),
            activo=True,
        )
        self.periodo_vencido = PeriodoAcademico.objects.create(
            codigo="2026-S1",
            nombre="Ordinario I 2026",
            fecha_inicio=hoy - timedelta(days=5),
            fecha_fin=hoy + timedelta(days=60),
            activo=True,
        )
        self.client.login(username="docente_test", password="Password123!")

    def test_valida_hora_inicio_menor_que_hora_fin(self):
        resp = self.client.post(
            reverse("disponibilidad:franja_crear"),
            {
                "periodo": self.periodo_vigente.id,
                "dia_semana": 1,
                "hora_inicio": "10:00",
                "hora_fin": "08:00",
            },
        )
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "La hora de fin debe ser estrictamente mayor que la hora de inicio")
        self.assertEqual(DisponibilidadDocente.objects.count(), 0)

    def test_no_permite_solapamiento_mismo_dia_y_periodo(self):
        DisponibilidadDocente.objects.create(
            docente=self.docente,
            periodo=self.periodo_vigente,
            dia_semana=1,
            hora_inicio=time(8, 0),
            hora_fin=time(11, 0),
        )

        # Intento de franja solapada (10:00 - 12:00)
        resp_solape = self.client.post(
            reverse("disponibilidad:franja_crear"),
            {
                "periodo": self.periodo_vigente.id,
                "dia_semana": 1,
                "hora_inicio": "10:00",
                "hora_fin": "12:00",
            },
        )
        self.assertEqual(resp_solape.status_code, 200)
        self.assertContains(resp_solape, "La franja se solapa con un bloque ya registrado")
        self.assertEqual(DisponibilidadDocente.objects.count(), 1)

        # Franja contigua exacta (11:00 - 13:00) sí debe permitirse
        resp_contigua = self.client.post(
            reverse("disponibilidad:franja_crear"),
            {
                "periodo": self.periodo_vigente.id,
                "dia_semana": 1,
                "hora_inicio": "11:00",
                "hora_fin": "13:00",
            },
            follow=True,
        )
        self.assertEqual(DisponibilidadDocente.objects.count(), 2)
        self.assertContains(resp_contigua, "Franja de disponibilidad registrada correctamente")

    def test_bloquea_registro_edicion_y_eliminacion_despues_fecha_limite(self):
        # Crear franja en período vencido directamente en BD
        franja_vencida = DisponibilidadDocente.objects.create(
            docente=self.docente,
            periodo=self.periodo_vencido,
            dia_semana=2,
            hora_inicio=time(14, 0),
            hora_fin=time(16, 0),
        )

        # 1. Bloqueo al crear
        resp_crear = self.client.post(
            reverse("disponibilidad:franja_crear"),
            {
                "periodo": self.periodo_vencido.id,
                "dia_semana": 3,
                "hora_inicio": "09:00",
                "hora_fin": "11:00",
            },
        )
        self.assertEqual(resp_crear.status_code, 200)
        self.assertContains(resp_crear, "El plazo para registrar o modificar disponibilidad")

        # 2. Bloqueo al editar
        resp_editar = self.client.get(reverse("disponibilidad:franja_editar", args=[franja_vencida.id]), follow=True)
        self.assertContains(resp_editar, "El plazo para registrar o modificar disponibilidad")

        # 3. Bloqueo al eliminar
        resp_eliminar = self.client.post(
            reverse("disponibilidad:franja_eliminar", args=[franja_vencida.id]), follow=True
        )
        self.assertTrue(DisponibilidadDocente.objects.filter(pk=franja_vencida.id).exists())
        self.assertContains(resp_eliminar, "El plazo para registrar o modificar disponibilidad")