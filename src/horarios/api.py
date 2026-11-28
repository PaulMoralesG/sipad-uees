"""API JSON de reglas de asignación (HU16, SIPAD-135). La consume la pantalla SIPAD-99."""
import json

from django.core.exceptions import ValidationError
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_GET, require_http_methods

from academico.models import Carrera, PeriodoAcademico
from seguridad.permisos import ROLES_REGLAS_ESCRITURA, ROLES_REGLAS_LECTURA, tiene_rol

from .models import ReglaAsignacion
from .motor.reglas import seleccionar_regla


def _exige_api(request, roles):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "Debes iniciar sesión."}, status=401)
    if not tiene_rol(request.user, roles):
        return JsonResponse({"error": "No tienes permiso para esta operación."}, status=403)
    return None


def regla_a_dict(regla):
    try:
        valor_tipado = regla.valor_tipado
    except ValueError:
        valor_tipado = None
    return {
        "id": regla.pk,
        "codigo": regla.codigo,
        "nombre": regla.nombre,
        "tipo": regla.tipo,
        "tipo_valor": regla.tipo_valor,
        "valor": regla.valor,
        "valor_tipado": valor_tipado,
        "unidad": regla.unidad,
        "descripcion": regla.descripcion,
        "activa": regla.activa,
        "periodo_id": regla.periodo_id,
        "carrera_id": regla.carrera_id,
    }


def _filtros_alcance(request):
    periodo = None
    carrera = None
    periodo_id = request.GET.get("periodo")
    carrera_id = request.GET.get("carrera")
    if periodo_id:
        periodo = get_object_or_404(PeriodoAcademico, pk=periodo_id)
    if carrera_id:
        carrera = get_object_or_404(Carrera, pk=carrera_id)
    return periodo, carrera


@require_GET
def regla_lista(request):
    rechazo = _exige_api(request, ROLES_REGLAS_LECTURA)
    if rechazo:
        return rechazo
    reglas = ReglaAsignacion.objects.all()
    codigo = request.GET.get("codigo")
    if codigo:
        reglas = reglas.filter(codigo=codigo)
    periodo_id = request.GET.get("periodo")
    carrera_id = request.GET.get("carrera")
    if periodo_id == "":
        reglas = reglas.filter(periodo__isnull=True)
    elif periodo_id:
        reglas = reglas.filter(periodo_id=periodo_id)
    if carrera_id == "":
        reglas = reglas.filter(carrera__isnull=True)
    elif carrera_id:
        reglas = reglas.filter(carrera_id=carrera_id)
    return JsonResponse({"reglas": [regla_a_dict(regla) for regla in reglas]})


@require_GET
def regla_detalle(request, pk):
    rechazo = _exige_api(request, ROLES_REGLAS_LECTURA)
    if rechazo:
        return rechazo
    regla = get_object_or_404(ReglaAsignacion, pk=pk)
    return JsonResponse({"regla": regla_a_dict(regla)})


@require_GET
def regla_vigente(request):
    """Devuelve la regla activa que gana por precedencia para el período y la carrera."""
    rechazo = _exige_api(request, ROLES_REGLAS_LECTURA)
    if rechazo:
        return rechazo
    codigo = request.GET.get("codigo")
    if not codigo:
        return JsonResponse({"error": "Indica el código de la regla."}, status=400)
    periodo, carrera = _filtros_alcance(request)
    regla = seleccionar_regla(codigo, periodo=periodo, carrera=carrera)
    return JsonResponse(
        {
            "codigo": codigo,
            "periodo_id": periodo.pk if periodo else None,
            "carrera_id": carrera.pk if carrera else None,
            "regla": regla_a_dict(regla) if regla else None,
        }
    )


def _datos_modificacion(request):
    if request.content_type and "application/json" in request.content_type:
        try:
            datos = json.loads(request.body.decode() or "{}")
        except json.JSONDecodeError:
            return None, JsonResponse({"error": "El cuerpo no es JSON válido."}, status=400)
        if not isinstance(datos, dict):
            return None, JsonResponse({"error": "El cuerpo debe ser un objeto JSON."}, status=400)
        return datos, None
    return request.POST, None


@require_http_methods(["POST", "PUT", "PATCH"])
def regla_modificar(request, pk):
    rechazo = _exige_api(request, ROLES_REGLAS_ESCRITURA)
    if rechazo:
        return rechazo
    regla = get_object_or_404(ReglaAsignacion, pk=pk)
    datos, error = _datos_modificacion(request)
    if error:
        return error
    if "valor" not in datos and "activa" not in datos:
        return JsonResponse({"error": "Indica valor o activa."}, status=400)
    if "valor" in datos:
        regla.valor = str(datos["valor"])
    if "activa" in datos:
        activa = datos["activa"]
        if isinstance(activa, str):
            activa = activa.strip().lower() in ("1", "true", "si", "sí", "on")
        regla.activa = bool(activa)
    try:
        regla.full_clean()
    except ValidationError as exc:
        detalle = exc.message_dict if hasattr(exc, "message_dict") else {"valor": exc.messages}
        return JsonResponse({"error": "Valor no válido para el tipo de la regla.", "detalle": detalle}, status=400)
    regla.save()
    return JsonResponse({"regla": regla_a_dict(regla)})
