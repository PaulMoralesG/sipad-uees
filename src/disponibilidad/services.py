from datetime import date, time
from django.db.models import Q
from django.utils import timezone

from academico.models import Docente, PeriodoAcademico
from auditoria.models import Auditoria
from .models import DisponibilidadDocente


def obtener_docente_usuario(user) -> Docente | None:
    if not user or not user.is_authenticated:
        return None
    docente = Docente.objects.filter(usuario=user, activo=True).first()
    if docente:
        return docente
    if user.email:
        return Docente.objects.filter(correo__iexact=user.email, activo=True).first()
    return None


def obtener_fecha_limite_periodo(periodo: PeriodoAcademico) -> date | None:
    # Soporta fecha_limite_disponibilidad si existe en el modelo; caso contrario usa fecha_inicio
    return getattr(periodo, "fecha_limite_disponibilidad", None) or getattr(periodo, "fecha_inicio", None)


def periodo_abierto_para_disponibilidad(periodo: PeriodoAcademico, hoy: date | None = None) -> tuple[bool, str]:
    hoy = hoy or timezone.localdate()
    if not getattr(periodo, "activo", True):
        return False, f"El período '{periodo}' no se encuentra activo."

    fecha_limite = obtener_fecha_limite_periodo(periodo)
    if fecha_limite and hoy > fecha_limite:
        return (
            False,
            f"El plazo para registrar o modificar disponibilidad en '{periodo}' venció el {fecha_limite:%d/%m/%Y}.",
        )
    return True, ""


def existe_solapamiento_franja(
    docente: Docente,
    periodo: PeriodoAcademico,
    dia_semana: int | str,
    hora_inicio: time,
    hora_fin: time,
    excluir_pk: int | None = None,
) -> DisponibilidadDocente | None:
    qs = DisponibilidadDocente.objects.filter(
        docente=docente,
        periodo=periodo,
        dia_semana=dia_semana,
    )
    if excluir_pk:
        qs = qs.exclude(pk=excluir_pk)

    return qs.filter(Q(hora_inicio__lt=hora_fin) & Q(hora_fin__gt=hora_inicio)).first()


def registrar_auditoria(usuario, tabla: str, registro_id: int, accion: str, detalle: str):
    if usuario and usuario.is_authenticated:
        Auditoria.objects.create(
            usuario=usuario,
            tabla_afectada=tabla,
            registro_id=registro_id,
            accion=accion,
            detalle=detalle,
        )