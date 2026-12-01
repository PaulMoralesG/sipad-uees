import json
import re
from unittest.mock import patch

from django.contrib.auth.models import User
from django.core import mail
from django.test import TestCase, override_settings
from django.urls import reverse


class RecuperacionHU01Tests(TestCase):
    def test_recuperacion_asocia_el_error_al_campo_correo(self):
        respuesta = self.client.post(reverse("password_reset"), {"email": "correo-invalido"})
        self.assertContains(respuesta, 'aria-invalid="true"')
        self.assertContains(respuesta, 'aria-describedby="id_email_error"')
        self.assertContains(respuesta, 'id="id_email_error"')

    def test_recuperacion_confirma_de_forma_condicional_si_no_hay_cuenta(self):
        respuesta = self.client.post(reverse("password_reset"), {"email": "inexistente@example.com"}, follow=True)
        self.assertContains(respuesta, "Si el correo está registrado, recibirás un enlace")
        self.assertEqual(len(mail.outbox), 0)

    def test_recuperacion_envia_correo_y_permite_clave_nueva(self):
        usuario = User.objects.create_user(
            "docente.demo", email="docente.demo@uees.edu.ec", password="Clave.Segura123"
        )
        respuesta = self.client.post(reverse("password_reset"), {"email": usuario.email}, follow=True)
        self.assertContains(respuesta, "Revisa tu correo")
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("SIPAD", mail.outbox[0].subject)
        ruta = re.search(r"https?://[^/\s]+(/recuperar/\S+)", mail.outbox[0].body).group(1)
        clave_nueva = "Otra.Clave456"
        redireccion = self.client.get(ruta)
        self.assertEqual(redireccion.status_code, 302)
        respuesta = self.client.post(
            redireccion.url,
            {"new_password1": clave_nueva, "new_password2": clave_nueva},
            follow=True,
        )
        self.assertContains(respuesta, "Contraseña actualizada")
        usuario.refresh_from_db()
        self.assertTrue(usuario.check_password(clave_nueva))

    @override_settings(
        EMAIL_BACKEND="config.email_backends.BrevoEmailBackend",
        BREVO_API_KEY="api-key-ficticia",
        BREVO_SENDER_EMAIL="remitente@example.invalid",
    )
    @patch("config.email_backends.HTTPSConnection")
    def test_recuperacion_completa_con_correo_entregado_al_backend_brevo(self, conexion):
        conexion.return_value.getresponse.return_value.status = 201
        clave_anterior = "Clave.Prueba123"
        usuario = User.objects.create_user(
            "qa.recuperacion", email="qa@example.invalid", password=clave_anterior,
        )

        respuesta = self.client.post(reverse("password_reset"), {"email": usuario.email}, follow=True, secure=True)
        self.assertContains(respuesta, "Revisa tu correo")
        conexion.return_value.request.assert_called_once()
        payload = json.loads(conexion.return_value.request.call_args.kwargs["body"])
        self.assertEqual(payload["to"], [{"email": usuario.email}])
        ruta = re.search(r"https://testserver(/recuperar/\S+)", payload["textContent"]).group(1)

        cambio = self.client.get(ruta, secure=True)
        self.assertEqual(cambio.status_code, 302)
        clave_nueva = "Nueva.Clave345"
        respuesta = self.client.post(
            cambio.url, {"new_password1": clave_nueva, "new_password2": clave_nueva},
            follow=True, secure=True,
        )
        self.assertContains(respuesta, "Contraseña actualizada")
        usuario.refresh_from_db()
        self.assertTrue(usuario.check_password(clave_nueva))
        self.assertFalse(usuario.check_password(clave_anterior))
        reutilizado = self.client.get(ruta, secure=True)
        self.assertFalse(reutilizado.context["validlink"])
