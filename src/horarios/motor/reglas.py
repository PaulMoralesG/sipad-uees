import logging

from django.core.exceptions import ValidationError
from django.db.models import Case, IntegerField, Q, Value, When

from horarios.models import ReglaAsignacion


logger = logging.getLogger(__name__)


def obtener_regla(codigo: str, periodo=None, carrera=None, default=None):
    """Devuelve el ``valor_tipado`` de la regla activa más específica para el contexto.

    Orden de precedencia:
      1. carrera + periodo
      2. solo carrera
      3. solo periodo
      4. general (carrera=None, periodo=None)

    Si no existe ninguna regla activa con ese código aplicable al contexto,
    retorna ``default``.
    """
    filtro_periodo = Q(periodo__isnull=True)
    if periodo is not None:
        filtro_periodo |= Q(periodo=periodo)

    filtro_carrera = Q(carrera__isnull=True)
    if carrera is not None:
        filtro_carrera |= Q(carrera=carrera)

    reglas = (
        ReglaAsignacion.objects.filter(activa=True, codigo=codigo)
        .filter(filtro_periodo, filtro_carrera)
        .annotate(
            precedencia=Case(
                When(carrera__isnull=False, periodo__isnull=False, then=Value(1)),
                When(carrera__isnull=False, periodo__isnull=True, then=Value(2)),
                When(carrera__isnull=True, periodo__isnull=False, then=Value(3)),
                default=Value(4),
                output_field=IntegerField(),
            )
        )
        .order_by("precedencia")
    )

    for regla in reglas:
        try:
            return regla.validar_valor()
        except ValidationError:
            logger.warning("Se omite la regla inválida %s (ID %s).", codigo, regla.pk)
    return default
