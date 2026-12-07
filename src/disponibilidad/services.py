from datetime import date, time

from django.contrib.auth import get_user_model
from django.core.mail import send_mail
from django.db import transaction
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


def cubre_disponibilidad_docente(
    *, docente_id: int, periodo_id: int, dia_semana: int, inicio: time, fin: time,
) -> bool:
    """Comprueba que toda la clase quede cubierta, incluso por franjas contiguas."""
    franjas = (
        DisponibilidadDocente.objects.filter(
            docente_id=docente_id, periodo_id=periodo_id, dia_semana=dia_semana,
            hora_inicio__lt=fin, hora_fin__gt=inicio,
        )
        .order_by("hora_inicio")
        .values_list("hora_inicio", "hora_fin")
    )
    cubierto_hasta = inicio
    for desde, hasta in franjas:
        if desde > cubierto_hasta:
            break
        cubierto_hasta = max(cubierto_hasta, hasta)
        if cubierto_hasta >= fin:
            return True
    return False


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


def programar_confirmacion_disponibilidad(docente: Docente, periodo: PeriodoAcademico) -> None:
    """Envía la selección guardada después de confirmar la transacción."""
    franjas = DisponibilidadDocente.objects.filter(docente=docente, periodo=periodo).order_by("dia_semana", "hora_inicio")
    detalle = "\n".join(
        f"- {f.get_dia_semana_display()} {f.hora_inicio:%H:%M} - {f.hora_fin:%H:%M}" for f in franjas
    ) or "- Sin franjas marcadas."
    asunto = f"SIPAD: disponibilidad guardada ({periodo})"
    mensaje = f"Hola, {docente.nombres}:\n\nTu disponibilidad para el período {periodo} quedó registrada así:\n\n{detalle}\n"
    transaction.on_commit(
        lambda: send_mail(asunto, mensaje, None, [docente.email], fail_silently=True),
        robust=True,
    )
