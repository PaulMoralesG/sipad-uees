"""API JSON de reglas de asignación (HU16, SIPAD-135)."""
import json

from django.core.exceptions import ValidationError
from django.db import transaction
from django.http import JsonResponse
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
        valor_tipado = regla.validar_valor()
    except ValidationError:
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
    filtros = {}
    for nombre in ("periodo", "carrera"):
        dato = request.GET.get(nombre)
        if dato:
            if not dato.isascii() or not dato.isdecimal() or len(dato) > 19:
                raise ValueError(nombre)
            dato = int(dato)
            if not 0 < dato <= 2**63 - 1:
                raise ValueError(nombre)
        filtros[nombre] = dato
    return filtros


@require_GET
def regla_lista(request):
    rechazo = _exige_api(request, ROLES_REGLAS_LECTURA)
    if rechazo:
        return rechazo
    reglas = ReglaAsignacion.objects.all()
    codigo = request.GET.get("codigo")
    if codigo:
        reglas = reglas.filter(codigo=codigo)
    try:
        filtros = _filtros_alcance(request)
    except ValueError as exc:
        return JsonResponse({"error": f"Filtro inválido: {exc}."}, status=400)
    for nombre, clave in filtros.items():
        if clave is not None:
            reglas = reglas.filter(**{f"{nombre}_id": clave if clave else None})
    return JsonResponse({"reglas": [regla_a_dict(regla) for regla in reglas]})


@require_GET
def regla_detalle(request, pk):
    rechazo = _exige_api(request, ROLES_REGLAS_LECTURA)
    if rechazo:
        return rechazo
    regla = ReglaAsignacion.objects.filter(pk=pk).first()
    if regla is None:
        return JsonResponse({"error": "No se encontró la regla."}, status=404)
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
    try:
        filtros = _filtros_alcance(request)
    except ValueError as exc:
        return JsonResponse({"error": f"Filtro inválido: {exc}."}, status=400)
    periodo = PeriodoAcademico.objects.filter(pk=filtros["periodo"]).first() if filtros["periodo"] else None
    carrera = Carrera.objects.filter(pk=filtros["carrera"]).first() if filtros["carrera"] else None
    if (filtros["periodo"] and not periodo) or (filtros["carrera"] and not carrera):
        return JsonResponse({"error": "No se encontró el período o la carrera."}, status=404)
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
            datos = json.loads(request.body or b"{}")
        except (ValueError, UnicodeError):
            return None, JsonResponse({"error": "El cuerpo no es JSON válido."}, status=400)
        if not isinstance(datos, dict):
            return None, JsonResponse({"error": "El cuerpo debe ser un objeto JSON."}, status=400)
        return datos, None
    return request.POST, None


@require_http_methods(["POST", "PUT", "PATCH"])
@transaction.atomic
def regla_modificar(request, pk):
    rechazo = _exige_api(request, ROLES_REGLAS_ESCRITURA)
    if rechazo:
        return rechazo
    regla = ReglaAsignacion.objects.select_for_update().order_by("pk").filter(pk=pk).first()
    if regla is None:
        return JsonResponse({"error": "No se encontró la regla."}, status=404)
    datos, error = _datos_modificacion(request)
    if error:
        return error
    if "valor" not in datos and "activa" not in datos:
        return JsonResponse({"error": "Indica valor o activa."}, status=400)
    if "valor" in datos:
        valor = datos["valor"]
        if isinstance(valor, list) and regla.tipo_valor == "LISTA":
            try:
                regla.valor = json.dumps(valor, ensure_ascii=False, allow_nan=False)
            except ValueError:
                return JsonResponse({"error": "La lista debe ser JSON válido."}, status=400)
        elif type(valor) in (str, int, bool):
            regla.valor = str(valor)
        else:
            return JsonResponse({"error": "El valor no corresponde al tipo de la regla."}, status=400)
    if "activa" in datos:
        activa = datos["activa"]
        if isinstance(activa, str):
            estados = {"true": True, "1": True, "sí": True, "si": True, "on": True,
                       "false": False, "0": False, "no": False, "off": False}
            activa = estados.get(activa.strip().lower())
        if type(activa) is not bool:
            return JsonResponse({"error": "Activa debe ser un valor booleano."}, status=400)
        regla.activa = activa
    try:
        regla.full_clean()
    except ValidationError as exc:
        detalle = exc.message_dict if hasattr(exc, "message_dict") else {"valor": exc.messages}
        return JsonResponse({"error": "Valor no válido para el tipo de la regla.", "detalle": detalle}, status=400)
    regla.save()
    return JsonResponse({"regla": regla_a_dict(regla)})
