"""Registra cada intento fallido de login contra el usuario existente (SIPAD-62)."""
from django.contrib.auth import get_user_model
from django.contrib.auth.signals import user_login_failed
from django.dispatch import receiver

from .bloqueo import registrar_intento_fallido


@receiver(user_login_failed)
def al_fallar_login(sender, credentials, **kwargs):
    username = (credentials or {}).get("username")
    if not username:
        return
    usuario = get_user_model().objects.filter(username=username).first()
    if usuario is None:
        return
    registrar_intento_fallido(usuario)
