"""API JSON del flujo de estados del horario (HU13 / SIPAD-126)."""
import json

from django.http import JsonResponse
from django.views.decorators.http import require_POST

from .flujo import (
    aprobar_horario_servicio,
    crear_nueva_version_servicio,
    publicar_horario_servicio,
    rechazar_horario_servicio,
)
from .services import enviar_horario_a_revision_servicio


def _auth(request):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "Debes iniciar sesión."}, status=401)
    return None


def _cuerpo(request):
    if request.content_type and "application/json" in request.content_type:
        try:
            datos = json.loads(request.body or b"{}")
        except (ValueError, UnicodeError):
            return None, JsonResponse({"error": "El cuerpo no es JSON válido."}, status=400)
        if not isinstance(datos, dict):
            return None, JsonResponse({"error": "El cuerpo debe ser un objeto JSON."}, status=400)
        return datos, None
    return request.POST, None


def _responder(resultado, clave):
    if resultado.get("permiso") is False:
        return JsonResponse(resultado, status=403)
    motivo = str(resultado.get("motivo", ""))
    if motivo.startswith("No existe"):
        return JsonResponse(resultado, status=404)
    return JsonResponse(resultado, status=200 if resultado.get(clave) else 400)


@require_POST
def enviar_revision(request, pk):
    rechazo = _auth(request)
    if rechazo:
        return rechazo
    return _responder(
        enviar_horario_a_revision_servicio(horario_id=pk, usuario=request.user),
        "enviado",
    )


@require_POST
def aprobar(request, pk):
    rechazo = _auth(request)
    if rechazo:
        return rechazo
    return _responder(aprobar_horario_servicio(horario_id=pk, usuario=request.user), "aprobado")


@require_POST
def rechazar(request, pk):
    rechazo = _auth(request)
    if rechazo:
        return rechazo
    datos, error = _cuerpo(request)
    if error:
        return error
    return _responder(
        rechazar_horario_servicio(
            horario_id=pk,
            usuario=request.user,
            observacion=datos.get("observacion", ""),
        ),
        "rechazado",
    )


@require_POST
def publicar(request, pk):
    rechazo = _auth(request)
    if rechazo:
        return rechazo
    return _responder(publicar_horario_servicio(horario_id=pk, usuario=request.user), "publicado")


@require_POST
def nueva_version(request, pk):
    rechazo = _auth(request)
    if rechazo:
        return rechazo
    return _responder(crear_nueva_version_servicio(horario_id=pk, usuario=request.user), "creado")
