"""Cuenta intentos fallidos y aplica el bloqueo de 15 minutos (SIPAD-62)."""
from datetime import timedelta

from django.utils import timezone

from .models import BloqueoCuenta

MAX_INTENTOS = 5
MINUTOS_BLOQUEO = 15


def obtener_bloqueo(usuario):
    bloqueo, _creado = BloqueoCuenta.objects.get_or_create(usuario=usuario)
    return bloqueo


def bloqueo_vigente(bloqueo):
    return bool(bloqueo.bloqueado_hasta and bloqueo.bloqueado_hasta > timezone.now())


def liberar_si_vencio(usuario):
    bloqueo = obtener_bloqueo(usuario)
    if bloqueo.bloqueado_hasta and bloqueo.bloqueado_hasta <= timezone.now():
        bloqueo.intentos_fallidos = 0
        bloqueo.bloqueado_hasta = None
        bloqueo.save(update_fields=["intentos_fallidos", "bloqueado_hasta"])
    return bloqueo


def mensaje_bloqueo(bloqueo):
    hora = timezone.localtime(bloqueo.bloqueado_hasta)
    return (
        f"La cuenta está bloqueada hasta las {hora:%H:%M} del {hora:%d/%m/%Y} "
        f"porque acumuló {MAX_INTENTOS} intentos fallidos. "
        f"El bloqueo dura {MINUTOS_BLOQUEO} minutos."
    )


def registrar_intento_fallido(usuario):
    bloqueo = liberar_si_vencio(usuario)
    if bloqueo_vigente(bloqueo):
        return bloqueo
    bloqueo.intentos_fallidos += 1
    if bloqueo.intentos_fallidos >= MAX_INTENTOS:
        bloqueo.bloqueado_hasta = timezone.now() + timedelta(minutes=MINUTOS_BLOQUEO)
    bloqueo.save(update_fields=["intentos_fallidos", "bloqueado_hasta"])
    return bloqueo


def reiniciar_intentos(usuario):
    BloqueoCuenta.objects.filter(usuario=usuario).update(intentos_fallidos=0, bloqueado_hasta=None)
