"""Reglas de la pantalla de aprobar y publicar horario (HU13 / SIPAD-127).

Define qué botones ve cada rol según el estado del horario (SIPAD-53) y delega los
cambios de estado en los servicios del flujo (SIPAD-126). Si un servicio todavía no
existe, la acción avisa en lugar de cambiar el estado, así la pantalla puede probarse
antes de integrar el backend.
"""
from auditoria.models import Auditoria
from seguridad.permisos import tiene_rol

from . import services
from .models import Horario
from .motor.choques import detectar_choques_horario

try:
    from .flujo import choques_que_bloquean
except ModuleNotFoundError as error:
    if error.name != f"{__package__}.flujo":
        raise

    def choques_que_bloquean(horario):
        return detectar_choques_horario(horario, incluir_vigentes_periodo=True)

ROLES_CONSULTA = ("Administrador", "Coordinador académico", "Director de carrera")
ROLES_DECIDE = ("Director de carrera", "Administrador")
ROLES_COORDINA = ("Coordinador académico", "Administrador")

ESTADOS_POR_ATENDER = ("En revisión", "Aprobado")
ROLES_SIN_LIMITE = ("Administrador", "Coordinador académico")
MENSAJE_FUERA_DE_ALCANCE = "Este horario es de una carrera que no tienes asignada."


def carreras_del_usuario(usuario):
    """Ids de las carreras que puede ver y decidir, o ``None`` si no tiene límite.

    Administración, Coordinación académica y superusuarios ven todas. Un Director de
    carrera solo ve las que tiene asignadas (``CarreraAsignada``); sin ninguna, no ve nada.
    """
    if usuario.is_superuser or usuario.groups.filter(name__in=ROLES_SIN_LIMITE).exists():
        return None
    return set(usuario.carreras_asignadas.values_list("carrera_id", flat=True))


def puede_ver(usuario, horario):
    carreras = carreras_del_usuario(usuario)
    return carreras is None or horario.carrera_id in carreras

# clave -> servicio que la ejecuta, parámetros extra y aviso de éxito si el servicio no lo trae.
ACCIONES = {
    "enviar": {"servicio": "enviar_horario_a_revision_servicio", "etiqueta": "Enviar a revisión", "estilo": "primary",
               "estados": ("Borrador",), "roles": ROLES_COORDINA,
               "confirma": "El horario pasará a «En revisión» y quedará pendiente del director de carrera."},
    "aprobar": {"servicio": "aprobar_horario_servicio", "etiqueta": "Aprobar", "estilo": "primary",
                "estados": ("En revisión",), "roles": ROLES_DECIDE,
                "confirma": "El horario pasará a «Aprobado» y la coordinación podrá publicarlo."},
    "rechazar": {"servicio": "rechazar_horario_servicio", "etiqueta": "Rechazar", "estilo": "danger",
                 "estados": ("En revisión",), "roles": ROLES_DECIDE, "observacion": True,
                 "confirma": "El horario volverá a la coordinación con tu observación."},
    "publicar": {"servicio": "publicar_horario_servicio", "etiqueta": "Publicar", "estilo": "primary",
                 "estados": ("Aprobado",), "roles": ROLES_COORDINA,
                 "confirma": "El horario pasará a «Publicado» y quedará disponible para consulta."},
    "nueva_version": {"servicio": "crear_nueva_version_servicio", "etiqueta": "Crear nueva versión", "estilo": "secondary",
                      "estados": ("Publicado",), "roles": ROLES_COORDINA,
                      "confirma": "Se creará una versión en Borrador; la publicada sigue vigente hasta reemplazarla."},
}

MENSAJE_SIN_SERVICIO = "Esta acción se habilitará cuando esté integrado el flujo de estados (SIPAD-126). No se cambió el estado."


def acciones_disponibles(usuario, horario):
    """Botones que ve este usuario para el horario, en orden de pantalla."""
    return [
        {"clave": clave, **datos}
        for clave, datos in ACCIONES.items()
        if horario.estado in datos["estados"] and tiene_rol(usuario, datos["roles"])
    ]


def explicar_sin_acciones(usuario, horario):
    """Texto que reemplaza a los botones cuando este usuario no puede actuar."""
    esperado = {
        "Borrador": "Pendiente de envío por Coordinación académica.",
        "En revisión": "Pendiente de aprobación del director de carrera.",
        "Aprobado": "Pendiente de publicación por Coordinación académica.",
        "Rechazado": "Rechazado: la coordinación debe corregirlo en una nueva versión.",
        "Publicado": "Publicado. Un cambio se hace con una nueva versión.",
    }
    return esperado.get(horario.estado, "")


def ejecutar(clave, horario, usuario, observacion=""):
    """Corre la acción y devuelve ``(ok, mensaje)``. Valida la observación del rechazo."""
    datos = ACCIONES.get(clave)
    if not puede_ver(usuario, horario):
        return False, MENSAJE_FUERA_DE_ALCANCE
    if datos is None or clave not in {a["clave"] for a in acciones_disponibles(usuario, horario)}:
        return False, "Esa acción no está permitida para este horario o tu rol."
    observacion = (observacion or "").strip()
    if datos.get("observacion") and not observacion:
        return False, "La observación es obligatoria para rechazar el horario."
    servicio = getattr(services, datos["servicio"], None)
    if servicio is None:
        return False, MENSAJE_SIN_SERVICIO
    argumentos = {"horario_id": horario.pk, "usuario": usuario}
    if datos.get("observacion"):
        argumentos["observacion"] = observacion
    resultado = servicio(**argumentos)
    ok = any(resultado.get(k) for k in ("ok", "enviado", "aprobado", "rechazado", "publicado", "creado"))
    return ok, resultado.get("motivo") or (f"{datos['etiqueta']}: listo." if ok else f"No se pudo: {datos['etiqueta'].lower()}.")


def horarios_por_atender(usuario=None):
    """Horarios que esperan decisión; con ``usuario``, solo los de sus carreras."""
    horarios = Horario.objects.filter(estado__in=ESTADOS_POR_ATENDER)
    carreras = None if usuario is None else carreras_del_usuario(usuario)
    if carreras is not None:
        horarios = horarios.filter(carrera_id__in=carreras)
    return list(horarios.select_related("carrera", "periodo").order_by("estado", "carrera__nombre", "-version"))


def _registro(horario, accion):
    return (
        Auditoria.objects.filter(entidad="horario", accion=accion, detalle__startswith=f"Registro {horario.pk}. ")
        .select_related("usuario")
        .first()
    )


def quien_envio(horario):
    """Último registro de envío a revisión del horario (usuario y fecha), o None."""
    return _registro(horario, "ENVIAR_REVISION")


def versiones(horario):
    """Versiones de la misma carrera y período, de la más nueva a la más antigua."""
    return list(
        Horario.objects.filter(periodo_id=horario.periodo_id, carrera_id=horario.carrera_id).order_by("-version")
    )
