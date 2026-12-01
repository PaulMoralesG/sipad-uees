"""Backend transaccional para los mensajes de Django enviados mediante Brevo."""
import json
import logging
from contextlib import closing
from email.utils import parseaddr
from http.client import HTTPException, HTTPSConnection

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.mail.backends.base import BaseEmailBackend
from django.core.validators import validate_email


logger = logging.getLogger(__name__)


class BrevoEmailError(Exception):
    """Fallo de configuración, transporte o aceptación del correo."""


def _destinatario(valor):
    nombre, email = parseaddr(valor)
    try:
        validate_email(email)
    except ValidationError:
        raise BrevoEmailError("Dirección de correo no válida.") from None
    return {"email": email, "name": nombre} if nombre else {"email": email}


class BrevoEmailBackend(BaseEmailBackend):
    def send_messages(self, email_messages):
        enviados = 0
        for mensaje in email_messages or ():
            if not mensaje.recipients():
                continue
            try:
                self._enviar(mensaje)
            except BrevoEmailError as error:
                if not self.fail_silently:
                    raise
                logger.warning("No se pudo enviar correo con Brevo: %s", error)
            else:
                enviados += 1
        return enviados

    def _enviar(self, mensaje):
        if not settings.BREVO_API_KEY or not settings.BREVO_SENDER_EMAIL:
            raise BrevoEmailError("Falta configurar la API de Brevo o el remitente verificado.")
        if not mensaje.to or mensaje.attachments or len(mensaje.reply_to) > 1:
            raise BrevoEmailError("El correo requiere destinatario principal, sin adjuntos y con hasta un Reply-To.")

        remitente = _destinatario(settings.BREVO_SENDER_EMAIL)
        remitente["name"] = settings.BREVO_SENDER_NAME or remitente.get("name") or "SIPAD"
        payload = {
            "sender": remitente,
            "to": [_destinatario(email) for email in mensaje.to],
            "subject": mensaje.subject,
        }
        for campo in ("cc", "bcc"):
            direcciones = getattr(mensaje, campo)
            if direcciones:
                payload[campo] = [_destinatario(email) for email in direcciones]
        if mensaje.reply_to:
            payload["replyTo"] = _destinatario(mensaje.reply_to[0])

        html = next(
            (alternativa.content for alternativa in getattr(mensaje, "alternatives", ())
             if alternativa.mimetype == "text/html"),
            None,
        )
        if html is not None or mensaje.content_subtype == "html":
            payload["htmlContent"] = html if html is not None else mensaje.body
        else:
            payload["textContent"] = mensaje.body

        headers = {
            "api-key": settings.BREVO_API_KEY,
            "content-type": "application/json",
            "accept": "application/json",
        }
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        try:
            with closing(HTTPSConnection("api.brevo.com", timeout=10)) as conexion:
                conexion.request("POST", "/v3/smtp/email", body=body, headers=headers)
                with closing(conexion.getresponse()) as respuesta:
                    estado = respuesta.status
        except (OSError, HTTPException):
            raise BrevoEmailError("Error de conexión HTTPS con el proveedor.") from None
        if estado != 201:
            raise BrevoEmailError(f"El proveedor respondió con HTTP {estado}.")
