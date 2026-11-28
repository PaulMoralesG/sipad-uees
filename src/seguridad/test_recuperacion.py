import re

from django.contrib.auth.models import User
from django.core import mail
from django.test import TestCase
from django.urls import reverse


class RecuperacionHU01Tests(TestCase):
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
