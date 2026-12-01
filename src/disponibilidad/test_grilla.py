"""Grilla semanal de disponibilidad (SIPAD-94)."""
import json
from datetime import time, timedelta
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core import mail
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from academico.models import Departamento, Docente, Facultad, Institucion, PeriodoAcademico
from auditoria.models import Auditoria

from .models import DisponibilidadDocente


class GrillaDisponibilidadTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user(username="docente_grilla", email="grilla@uees.edu.ec")
        cls.user.groups.add(Group.objects.get(name="Docente"))
        institucion = Institucion.objects.create(nombre="UEES")
        facultad = Facultad.objects.create(institucion=institucion, codigo="FING", nombre="Ingeniería")
        departamento = Departamento.objects.create(facultad=facultad, nombre="Computación")
        cls.docente = Docente.objects.create(
            departamento=departamento, cedula="0000000009", nombres="Docente Grilla",
            email="grilla@uees.edu.ec", tipo_contrato="Tiempo completo", carga_maxima=6,
        )
        hoy = timezone.localdate()
        cls.abierto = PeriodoAcademico.objects.create(
            codigo="2027-1", fecha_inicio=hoy + timedelta(days=15), fecha_fin=hoy + timedelta(days=120),
            fecha_limite_disponibilidad=hoy,
        )
        cls.vencido = PeriodoAcademico.objects.create(
            codigo="2027-2", fecha_inicio=hoy + timedelta(days=30), fecha_fin=hoy + timedelta(days=160),
            fecha_limite_disponibilidad=hoy - timedelta(days=1),
        )

    def setUp(self):
        self.client.force_login(self.user)

    def guardar(self, *celdas, periodo=None):
        return self.client.post(
            reverse("disponibilidad:index"),
            {"periodo": (periodo or self.abierto).pk, "celda": list(celdas)},
            follow=True,
        )

    def franjas(self):
        return list(
            DisponibilidadDocente.objects.order_by("dia_semana", "hora_inicio")
            .values_list("dia_semana", "hora_inicio", "hora_fin")
        )

    def crear(self, dia, inicio, fin, periodo=None):
        return DisponibilidadDocente.objects.create(
            docente=self.docente, periodo=periodo or self.abierto, dia_semana=dia,
            hora_inicio=inicio, hora_fin=fin,
        )

    def test_muestra_grilla_y_carga_maxima(self):
        respuesta = self.client.get(reverse("disponibilidad:index"), {"periodo": self.abierto.pk})
        self.assertContains(respuesta, 'name="celda"', count=42)
        self.assertContains(respuesta, "6 horas")
        self.assertContains(respuesta, "07:00 - 09:00")
        self.assertContains(respuesta, f'{reverse("disponibilidad:franja_crear")}?periodo={self.abierto.pk}')

    def test_guarda_y_desmarca_con_auditoria(self):
        self.assertContains(self.guardar("1-0", "2-1"), "Disponibilidad guardada correctamente")
        self.assertEqual(self.franjas(), [(1, time(7), time(9)), (2, time(9), time(11))])
        self.guardar("2-1")
        self.assertEqual(self.franjas(), [(2, time(9), time(11))])
        self.assertEqual(Auditoria.objects.filter(entidad="disponibilidad_docente").count(), 2)

    def test_no_guarda_si_supera_la_carga_maxima(self):
        self.guardar("1-0")
        respuesta = self.guardar("1-0", "1-1", "1-2", "1-3")
        self.assertContains(respuesta, "Superaste tu carga máxima semanal de 6 horas")
        self.assertEqual(self.franjas(), [(1, time(7), time(9))])

    def test_bloquea_el_periodo_vencido(self):
        self.crear(1, time(7), time(9), periodo=self.vencido)
        respuesta = self.guardar("2-0", periodo=self.vencido)
        self.assertContains(respuesta, "El plazo para registrar o modificar disponibilidad")
        self.assertEqual(self.franjas(), [(1, time(7), time(9))])
        pantalla = self.client.get(reverse("disponibilidad:index"), {"periodo": self.vencido.pk})
        self.assertContains(pantalla, 'value="2-0" aria-label="Martes 07:00 - 09:00" disabled')
        self.assertNotContains(pantalla, reverse("disponibilidad:franja_crear"))

    def test_conserva_franjas_con_otro_horario(self):
        self.crear(1, time(10), time(12))
        pantalla = self.client.get(reverse("disponibilidad:index"), {"periodo": self.abierto.pk})
        self.assertContains(pantalla, "Franjas con otro horario")
        self.guardar("1-1", "2-0")
        self.assertEqual(self.franjas(), [(1, time(10), time(12)), (2, time(7), time(9))])

    def test_conserva_una_franja_larga_sin_cambios(self):
        franja = self.crear(3, time(7), time(11))
        self.guardar("3-0", "3-1")
        self.assertEqual(DisponibilidadDocente.objects.get().pk, franja.pk)
        self.guardar("3-1")
        self.assertEqual(self.franjas(), [(3, time(9), time(11))])

    def test_envia_correo_solo_cuando_guarda(self):
        with self.captureOnCommitCallbacks(execute=True):
            self.guardar("1-0")
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ["grilla@uees.edu.ec"])
        self.assertIn("Lunes 07:00 - 09:00", mail.outbox[0].body)
        with self.captureOnCommitCallbacks(execute=True):
            self.guardar("1-0", "1-1", "1-2", "1-3")
        self.assertEqual(len(mail.outbox), 1)

    def test_el_formulario_de_franja_valida_la_carga_maxima(self):
        self.crear(1, time(7), time(11))
        datos = {"periodo": self.abierto.pk, "dia_semana": 2, "hora_inicio": "07:00", "hora_fin": "10:00"}
        respuesta = self.client.post(reverse("disponibilidad:franja_crear"), datos)
        self.assertContains(respuesta, "Superaste tu carga máxima semanal de 6 horas")
        self.assertEqual(DisponibilidadDocente.objects.count(), 1)
        datos["hora_fin"] = "09:00"
        self.assertEqual(self.client.post(reverse("disponibilidad:franja_crear"), datos).status_code, 302)

    def test_rechaza_celdas_inexistentes_y_conserva_la_seleccion_anterior(self):
        franja = self.crear(1, time(7), time(9))
        with self.captureOnCommitCallbacks(execute=True):
            respuesta = self.guardar("7-0", "2-0")
        self.assertContains(respuesta, "La selección contiene franjas no válidas")
        self.assertEqual(DisponibilidadDocente.objects.get().pk, franja.pk)
        self.assertEqual(len(mail.outbox), 0)

        self.assertContains(self.guardar(), "Disponibilidad guardada correctamente")
        self.assertEqual(self.franjas(), [])

    def test_la_carga_maxima_incluye_la_duracion_completa_de_franjas_existentes(self):
        self.crear(1, time(7), time(11, 0, 1))
        self.assertContains(self.guardar("2-0"), "Superaste tu carga máxima semanal")
        respuesta = self.client.post(
            reverse("disponibilidad:franja_crear"),
            {"periodo": self.abierto.pk, "dia_semana": 2, "hora_inicio": "07:00", "hora_fin": "09:00"},
        )
        self.assertContains(respuesta, "Superaste tu carga máxima semanal")
        self.assertEqual(DisponibilidadDocente.objects.count(), 1)

    def test_el_correo_confirma_las_franjas_de_la_operacion_guardada(self):
        with self.captureOnCommitCallbacks(execute=True):
            self.guardar("1-0")
            DisponibilidadDocente.objects.update(dia_semana=2)
        self.assertIn("Lunes 07:00 - 09:00", mail.outbox[0].body)
        self.assertNotIn("Martes", mail.outbox[0].body)

    @override_settings(
        EMAIL_BACKEND="config.email_backends.BrevoEmailBackend",
        BREVO_API_KEY="api-key-ficticia",
        BREVO_SENDER_EMAIL="remitente@example.invalid",
    )
    @patch("config.email_backends.HTTPSConnection")
    def test_el_guardado_envia_la_confirmacion_por_el_backend_brevo(self, conexion):
        conexion.return_value.getresponse.return_value.status = 201
        with self.captureOnCommitCallbacks(execute=True):
            self.assertContains(self.guardar("1-0"), "Disponibilidad guardada correctamente")
            conexion.assert_not_called()
        conexion.return_value.request.assert_called_once()
        payload = json.loads(conexion.return_value.request.call_args.kwargs["body"])
        self.assertEqual(payload["to"], [{"email": self.user.email}])
        self.assertIn("disponibilidad guardada", payload["subject"])
        self.assertIn("Lunes 07:00 - 09:00", payload["textContent"])
        self.assertEqual(self.franjas(), [(1, time(7), time(9))])
