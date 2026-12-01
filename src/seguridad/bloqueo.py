"""Parámetros y mensaje del bloqueo por intentos (SIPAD-62)."""
from django.utils import timezone

MAX_INTENTOS = 5
MINUTOS_BLOQUEO = 15


def mensaje_bloqueo(bloqueado_hasta):
    hora = timezone.localtime(bloqueado_hasta)
    return (
        f"La cuenta está bloqueada hasta las {hora:%H:%M} del {hora:%d/%m/%Y} "
        f"porque acumuló {MAX_INTENTOS} intentos fallidos."
    )
