import logging

from django.core.exceptions import ValidationError
from django.db.models import Case, IntegerField, Q, Value, When

from horarios.models import ReglaAsignacion


logger = logging.getLogger(__name__)


def seleccionar_regla(codigo: str, periodo=None, carrera=None):
    """Devuelve la regla activa y válida más específica para el contexto.

    Orden de precedencia:
      1. carrera + periodo
      2. solo carrera
      3. solo periodo
      4. general (carrera=None, periodo=None)

    Devuelve None si no hay una regla válida aplicable.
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
            prioridad=Case(
                When(carrera__isnull=False, periodo__isnull=False, then=Value(1)),
                When(carrera__isnull=False, periodo__isnull=True, then=Value(2)),
                When(carrera__isnull=True, periodo__isnull=False, then=Value(3)),
                default=Value(4),
                output_field=IntegerField(),
            )
        )
        .order_by("prioridad")
    )

    for regla in reglas:
        try:
            regla.validar_valor()
        except ValidationError:
            logger.warning("Se omite la regla inválida %s (ID %s).", codigo, regla.pk)
        else:
            return regla
    return None


def obtener_regla(codigo: str, periodo=None, carrera=None, default=None):
    regla = seleccionar_regla(codigo, periodo=periodo, carrera=carrera)
    return regla.valor_tipado if regla else default
