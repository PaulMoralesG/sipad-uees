"""Formulario de acceso con bloqueo por intentos (HU01, SIPAD-62)."""
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm
from django.core.exceptions import ValidationError

from .bloqueo import bloqueo_vigente, liberar_si_vencio, mensaje_bloqueo, reiniciar_intentos

User = get_user_model()


class FormularioLogin(AuthenticationForm):
    """Rechaza la cuenta bloqueada antes de autenticar y limpia los intentos al entrar."""

    def clean(self):
        username = self.cleaned_data.get("username")
        if username:
            usuario = User.objects.filter(username=username).first()
            if usuario is not None:
                bloqueo = liberar_si_vencio(usuario)
                if bloqueo_vigente(bloqueo):
                    raise ValidationError(mensaje_bloqueo(bloqueo), code="bloqueado")
        return super().clean()

    def confirm_login_allowed(self, user):
        super().confirm_login_allowed(user)
        reiniciar_intentos(user)
