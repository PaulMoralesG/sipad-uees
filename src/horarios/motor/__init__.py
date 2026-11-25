"""Motor de generación de horarios (HU10) y validación de choques (HU11).

Responsable: Wilson Muñoz. Rama sugerida: feature/SIPAD-32-generar-horario y
feature/SIPAD-33-choques-horario.

Este paquete solo trae la función base de solapamiento para que el equipo parta
de algo probado; la lógica completa la implementa el responsable.
"""
from .choques import se_solapan  # noqa: F401
# src/horarios/motor/reglas.py
from django.db.models import Case, IntegerField, Q, Value, When

from horarios.models import ReglaAsignacion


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

    regla = (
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
        .first()
    )

    return regla.valor_tipado if regla is not None else default