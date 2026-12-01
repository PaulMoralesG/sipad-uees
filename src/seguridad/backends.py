from datetime import timedelta

from django.contrib.auth import get_user_model
from django.contrib.auth.backends import ModelBackend
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.utils import timezone

from .bloqueo import MAX_INTENTOS, MINUTOS_BLOQUEO, mensaje_bloqueo
from .models import BloqueoCuenta


class BackendBloqueoCuenta(ModelBackend):
    """Aplica la política de intentos a todos los accesos de Django."""

    def authenticate(self, request, username=None, password=None, **kwargs):
        usuarios = get_user_model()
        identificador = username if username is not None else kwargs.get(usuarios.USERNAME_FIELD)
        if identificador is None or password is None:
            return None

        with transaction.atomic():
            try:
                usuario = usuarios._default_manager.select_for_update().get(
                    **{usuarios.USERNAME_FIELD: identificador}
                )
            except usuarios.DoesNotExist:
                usuarios().set_password(password)
                raise PermissionDenied

            valida = usuario.check_password(password)
            if not self.user_can_authenticate(usuario):
                raise PermissionDenied

            bloqueo, _ = BloqueoCuenta.objects.get_or_create(usuario=usuario)
            ahora = timezone.now()
            if bloqueo.bloqueado_hasta and bloqueo.bloqueado_hasta > ahora:
                if request is not None and valida:
                    request.sipad_mensaje_bloqueo = mensaje_bloqueo(bloqueo.bloqueado_hasta)
            elif valida:
                BloqueoCuenta.objects.filter(pk=bloqueo.pk).update(
                    intentos_fallidos=0, bloqueado_hasta=None,
                )
                return usuario
            else:
                intentos = 1 if bloqueo.bloqueado_hasta else bloqueo.intentos_fallidos + 1
                limite = ahora + timedelta(minutes=MINUTOS_BLOQUEO) if intentos >= MAX_INTENTOS else None
                BloqueoCuenta.objects.filter(pk=bloqueo.pk).update(
                    intentos_fallidos=intentos, bloqueado_hasta=limite,
                )

        # Confirma el contador antes de impedir el acceso por otros backends.
        raise PermissionDenied
