from datetime import date, time

from django.contrib.auth import get_user_model
from django.utils import timezone

from academico.models import Docente, PeriodoAcademico

from .models import DisponibilidadDocente


def obtener_docente_usuario(user, *, bloquear=False) -> Docente | None:
    if not user.is_authenticated or not user.is_active or not user.email:
        return None
    if not user.groups.filter(name="Docente").exists():
        return None
    if get_user_model().objects.filter(email__iexact=user.email, is_active=True).exclude(pk=user.pk).exists():
        return None

    docentes = Docente.objects.filter(email__iexact=user.email).order_by("pk")
    if bloquear:
        docentes = docentes.select_for_update()
    coincidencias = list(docentes[:2])
    return coincidencias[0] if len(coincidencias) == 1 else None


def obtener_fecha_limite_periodo(periodo: PeriodoAcademico) -> date:
    return periodo.fecha_limite_disponibilidad or periodo.fecha_inicio


def periodo_abierto_para_disponibilidad(periodo: PeriodoAcademico, hoy: date | None = None) -> tuple[bool, str]:
    if periodo.estado == "Cerrado":
        return False, f"El período '{periodo}' está cerrado."

    fecha_limite = obtener_fecha_limite_periodo(periodo)
    if (hoy or timezone.localdate()) > fecha_limite:
        return (
            False,
            f"El plazo para registrar o modificar disponibilidad en '{periodo}' venció el {fecha_limite:%d/%m/%Y}.",
        )
    return True, ""


def existe_solapamiento_franja(
    docente: Docente,
    periodo: PeriodoAcademico,
    dia_semana: int,
    hora_inicio: time,
    hora_fin: time,
    excluir_pk: int | None = None,
) -> DisponibilidadDocente | None:
    return (
        DisponibilidadDocente.objects.filter(
            docente=docente,
            periodo=periodo,
            dia_semana=dia_semana,
            hora_inicio__lt=hora_fin,
            hora_fin__gt=hora_inicio,
        )
        .exclude(pk=excluir_pk)
        .first()
    )
