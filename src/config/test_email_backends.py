import json
import os
import runpy
from pathlib import Path
from unittest.mock import patch

from django.core.mail import EmailMessage, EmailMultiAlternatives
from django.test import SimpleTestCase, override_settings

from .email_backends import BrevoEmailBackend, BrevoEmailError


class EmailSettingsTests(SimpleTestCase):
    ruta = str(Path(__file__).with_name("settings.py"))

    def test_render_selecciona_brevo_y_admite_el_remitente_existente(self):
        with patch.dict(os.environ, {
            "RENDER": "true", "SIPAD_DEBUG": "0",
            "SIPAD_BREVO_API_KEY": "api-key-ficticia",
            "SIPAD_FROM_EMAIL": "qa@example.invalid",
        }, clear=True):
            config = runpy.run_path(self.ruta)
        self.assertEqual(config["EMAIL_BACKEND"], "config.email_backends.BrevoEmailBackend")
        self.assertEqual(config["BREVO_API_KEY"], "api-key-ficticia")
        self.assertEqual(config["BREVO_SENDER_EMAIL"], "qa@example.invalid")

    def test_desarrollo_usa_consola_y_respeta_una_seleccion_explicita(self):
        with patch.dict(os.environ, {"SIPAD_DEBUG": "1"}, clear=True):
            config = runpy.run_path(self.ruta)
        self.assertEqual(config["EMAIL_BACKEND"], "django.core.mail.backends.console.EmailBackend")
        with patch.dict(os.environ, {"SIPAD_EMAIL_BACKEND": "django.core.mail.backends.locmem.EmailBackend"}, clear=True):
            config = runpy.run_path(self.ruta)
        self.assertEqual(config["EMAIL_BACKEND"], "django.core.mail.backends.locmem.EmailBackend")


@override_settings(
    BREVO_API_KEY="api-key-ficticia",
    BREVO_SENDER_EMAIL="SIPAD QA <remitente@example.invalid>",
    BREVO_SENDER_NAME="",
)
class BrevoEmailBackendTests(SimpleTestCase):
    @patch("config.email_backends.HTTPSConnection")
    def test_envia_texto_por_https_y_cuenta_la_aceptacion(self, conexion):
        conexion.return_value.getresponse.return_value.status = 201
        mensaje = EmailMessage("Confirmación", "Lunes de 07:00 a 09:00", to=["QA <qa@example.invalid>"])

        self.assertEqual(BrevoEmailBackend().send_messages([mensaje]), 1)

        conexion.assert_called_once_with("api.brevo.com", timeout=10)
        llamada = conexion.return_value.request.call_args
        self.assertEqual(llamada.args, ("POST", "/v3/smtp/email"))
        self.assertEqual(llamada.kwargs["headers"]["api-key"], "api-key-ficticia")
        self.assertEqual(json.loads(llamada.kwargs["body"]), {
            "sender": {"email": "remitente@example.invalid", "name": "SIPAD QA"},
            "to": [{"email": "qa@example.invalid", "name": "QA"}],
            "subject": "Confirmación",
            "textContent": "Lunes de 07:00 a 09:00",
        })
        conexion.return_value.close.assert_called_once()

    @patch("config.email_backends.HTTPSConnection")
    def test_conserva_direcciones_opcionales_y_la_version_html(self, conexion):
        conexion.return_value.getresponse.return_value.status = 201
        mensaje = EmailMultiAlternatives(
            "Aviso", "Texto", to=["qa@example.invalid"], cc=["copia@example.invalid"],
            bcc=["oculta@example.invalid"], reply_to=["respuesta@example.invalid"],
        )
        mensaje.attach_alternative("<p>Aviso de prueba</p>", "text/html")

        self.assertEqual(BrevoEmailBackend().send_messages([mensaje]), 1)

        payload = json.loads(conexion.return_value.request.call_args.kwargs["body"])
        self.assertEqual(payload["cc"], [{"email": "copia@example.invalid"}])
        self.assertEqual(payload["bcc"], [{"email": "oculta@example.invalid"}])
        self.assertEqual(payload["replyTo"], {"email": "respuesta@example.invalid"})
        self.assertEqual(payload["htmlContent"], "<p>Aviso de prueba</p>")
        self.assertNotIn("textContent", payload)

    @patch("config.email_backends.HTTPSConnection")
    def test_rechazo_del_proveedor_se_registra_sin_exponer_el_mensaje(self, conexion):
        conexion.return_value.getresponse.return_value.status = 429
        mensaje = EmailMessage("Aviso privado", "Contenido de prueba", to=["qa@example.invalid"])

        with self.assertLogs("config.email_backends", level="WARNING") as registros:
            self.assertEqual(BrevoEmailBackend(fail_silently=True).send_messages([mensaje]), 0)
        self.assertIn("HTTP 429", registros.output[0])
        self.assertNotIn("qa@example.invalid", registros.output[0])
        self.assertNotIn("api-key-ficticia", registros.output[0])
        conexion.return_value.request.assert_called_once()

    @patch("config.email_backends.HTTPSConnection")
    def test_un_error_de_red_se_devuelve_sin_datos_del_transporte(self, conexion):
        conexion.return_value.request.side_effect = TimeoutError("detalle de prueba")
        mensaje = EmailMessage("Aviso", "Contenido", to=["qa@example.invalid"])

        with self.assertRaisesRegex(BrevoEmailError, "conexión HTTPS"):
            BrevoEmailBackend().send_messages([mensaje])
        conexion.return_value.request.assert_called_once()

    @override_settings(BREVO_API_KEY="")
    @patch("config.email_backends.HTTPSConnection")
    def test_configuracion_incompleta_y_mensajes_sin_destinatario_no_abren_conexion(self, conexion):
        backend = BrevoEmailBackend()
        self.assertEqual(backend.send_messages([EmailMessage("Ignorado", "Sin destinatarios")]), 0)
        with self.assertRaisesRegex(BrevoEmailError, "Falta configurar"):
            backend.send_messages([EmailMessage("Aviso", "Contenido", to=["qa@example.invalid"])])
        conexion.assert_not_called()
