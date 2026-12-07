from django.contrib.auth.forms import AuthenticationForm
from django.core.exceptions import ValidationError


class FormularioLogin(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].widget.attrs.pop("autofocus", None)

    @property
    def mensaje_bloqueo(self):
        return getattr(self.request, "sipad_mensaje_bloqueo", "")

    def get_invalid_login_error(self):
        if self.mensaje_bloqueo:
            return ValidationError(self.mensaje_bloqueo, code="bloqueado")
        return super().get_invalid_login_error()
