import re

from django.contrib.auth.models import User
from django.core import mail
from django.test import TestCase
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
