"""Flujo de estados del horario (HU13 / SIPAD-126, reglas SIPAD-53).

Borrador → En revisión → Aprobado → Publicado.
El rechazo exige observación, deja la versión en Rechazado y abre otra en Borrador.
Un Publicado no se edita: se corrige con una versión nueva y sigue vigente hasta
que esa versión se publica. Los choques salen del motor (SIPAD-100 / SIPAD-54).
"""
from dataclasses import asdict

from django.db import transaction
from django.db.models import Max

from academico.models import PeriodoAcademico
from seguridad.permisos import puede_decidir_horario_en_carrera, tiene_rol

from .models import AsignacionHorario, Horario
from .motor.choques import detectar_choques_horario

ROLES_APRUEBA = ("Director de carrera", "Administrador")
ROLES_PUBLICA = ("Coordinador académico", "Administrador")
ESTADOS_VERSION_ABIERTA = ("Borrador", "En revisión", "Aprobado")
MENSAJE_OTRA_CARRERA = "Este horario es de una carrera que no tienes asignada."


def choques_que_bloquean(horario):
    """Choques internos y contra otras carreras.

    El motor también marca el cruce con otra versión de la misma carrera. Esa
    versión es la que esta propuesta va a reemplazar y sigue vigente solo hasta
    publicarla, así que no impide el cambio de estado.
    """
    choques = detectar_choques_horario(horario, incluir_vigentes_periodo=True)
    ids = {choque.asignacion_b_id for choque in choques if choque.asignacion_b_id}
    if not ids:
        return choques
    de_otra_version = set(
        AsignacionHorario.objects.filter(pk__in=ids, horario__carrera_id=horario.carrera_id)
        .exclude(horario_id=horario.pk)
        .values_list("pk", flat=True)
    )
    if not de_otra_version:
        return choques
    return [choque for choque in choques if choque.asignacion_b_id not in de_otra_version]


def paralelos_sin_asignar(horario):
    from demanda.models import Paralelo

    return list(
        Paralelo.objects.filter(
            demanda__periodo_id=horario.periodo_id,
            demanda__carrera_id=horario.carrera_id,
        )
        .exclude(pk__in=horario.asignaciones.values("paralelo_id"))
        .select_related("demanda__curso")
        .order_by("demanda__curso__codigo", "codigo")
    )


def _detalle_pendientes(pendientes):
    return [
        {"paralelo_id": paralelo.pk, "codigo": paralelo.codigo, "curso": paralelo.demanda.curso.codigo}
        for paralelo in pendientes
    ]


def _base(clave, horario, motivo, choques=(), pendientes=()):
    datos = {
        clave: False,
        "motivo": motivo,
        "total_choques": len(choques),
        "choques": [asdict(choque) for choque in choques],
        "pendientes": _detalle_pendientes(pendientes),
    }
    if horario is not None:
        datos.update(horario_id=horario.pk, version=horario.version, estado=horario.estado)
    return datos


def bloqueo_por_publicacion_posterior(horario, clave):
    """Una versión histórica no puede avanzar ni servir de base para una corrección."""
    if Horario.objects.filter(
        periodo_id=horario.periodo_id,
        carrera_id=horario.carrera_id,
        estado="Publicado",
        version__gt=horario.version,
    ).exists():
        return _base(clave, horario, "Ya existe una versión publicada posterior de esta carrera.")
    return None


def _no_existe(horario_id, clave):
    return _base(clave, None, f"No existe el horario con ID {horario_id}.")


def _sin_permiso(clave, motivo):
    datos = _base(clave, None, motivo)
    datos["permiso"] = False
    return datos


def _cargar(horario_id):
    try:
        periodo_id = Horario.objects.values_list("periodo_id", flat=True).get(pk=horario_id)
        PeriodoAcademico.objects.select_for_update().get(pk=periodo_id)
        horario = (
            Horario.objects.select_for_update(of=("self",))
            .select_related("periodo", "carrera")
            .get(pk=horario_id, periodo_id=periodo_id)
        )
    except (Horario.DoesNotExist, PeriodoAcademico.DoesNotExist):
        return None
    return horario


def _auditar(usuario, horario, accion, detalle):
    if usuario is not None and getattr(usuario, "is_authenticated", False):
        from auditoria.services import registrar_auditoria

        registrar_auditoria(usuario, "horario", horario.pk, accion, detalle)


def _copiar_asignaciones(origen, destino):
    AsignacionHorario.objects.bulk_create(
        [
            AsignacionHorario(
                horario=destino,
                paralelo_id=bloque.paralelo_id,
                docente_id=bloque.docente_id,
                recurso_id=bloque.recurso_id,
                dia_semana=bloque.dia_semana,
                hora_inicio=bloque.hora_inicio,
                hora_fin=bloque.hora_fin,
            )
            for bloque in origen.asignaciones.all()
        ]
    )


def _abrir_version(horario):
    ultima = (
        Horario.objects.filter(periodo_id=horario.periodo_id, carrera_id=horario.carrera_id)
        .aggregate(maxima=Max("version"))["maxima"]
        or 0
    )
    nueva = Horario.objects.create(
        periodo_id=horario.periodo_id,
        carrera_id=horario.carrera_id,
        version=ultima + 1,
        estado="Borrador",
    )
    _copiar_asignaciones(horario, nueva)
    return nueva


def _condiciones(horario, verbo, clave):
    choques = choques_que_bloquean(horario)
    pendientes = paralelos_sin_asignar(horario)
    if not choques and not pendientes:
        return None
    partes = []
    if choques:
        partes.append(f"{len(choques)} choque(s) interno(s) o con otras carreras")
    if pendientes:
        lista = ", ".join(f"{item['curso']}-{item['codigo']}" for item in _detalle_pendientes(pendientes))
        partes.append(f"paralelos sin asignar ({lista})")
    return _base(
        clave,
        horario,
        f"No se puede {verbo} el horario v{horario.version}: {'; '.join(partes)}.",
        choques,
        pendientes,
    )


@transaction.atomic
def aprobar_horario_servicio(*, horario_id: int, usuario=None) -> dict:
    """Pasa de En revisión a Aprobado. Solo Dirección de carrera (o Administración)."""
    horario = _cargar(horario_id)
    if horario is None:
        return _no_existe(horario_id, "aprobado")
    if usuario is not None and not tiene_rol(usuario, ROLES_APRUEBA):
        return _sin_permiso(
            "aprobado",
            "Solo el Director de carrera puede aprobar un horario. La Coordinación lo envía y lo publica.",
        )
    if usuario is not None and not puede_decidir_horario_en_carrera(usuario, horario.carrera_id):
        return _sin_permiso("aprobado", MENSAJE_OTRA_CARRERA)
    if horario.estado != "En revisión":
        return _base(
            "aprobado",
            horario,
            f"El horario v{horario.version} está en '{horario.estado}'. Solo se aprueba desde 'En revisión'.",
        )
    bloqueo = bloqueo_por_publicacion_posterior(horario, "aprobado")
    if bloqueo:
        return bloqueo
    bloqueo = _condiciones(horario, "aprobar", "aprobado")
    if bloqueo:
        return bloqueo
    horario.estado = "Aprobado"
    horario.save(update_fields=["estado"])
    _auditar(
        usuario,
        horario,
        "APROBAR",
        f"Horario {horario.carrera.codigo} ({horario.periodo.codigo}) v{horario.version} aprobado.",
    )
    return {
        "aprobado": True,
        "horario_id": horario.pk,
        "version": horario.version,
        "estado": horario.estado,
        "motivo": f"Horario v{horario.version} aprobado. La Coordinación ya puede publicarlo.",
        "total_choques": 0,
        "choques": [],
        "pendientes": [],
    }


@transaction.atomic
def rechazar_horario_servicio(*, horario_id: int, usuario=None, observacion: str = "") -> dict:
    """Rechaza con observación obligatoria y abre la corrección como nueva versión en Borrador."""
    horario = _cargar(horario_id)
    if horario is None:
        return _no_existe(horario_id, "rechazado")
    if usuario is not None and not tiene_rol(usuario, ROLES_APRUEBA):
        return _sin_permiso(
            "rechazado",
            "Solo el Director de carrera puede rechazar un horario.",
        )
    if usuario is not None and not puede_decidir_horario_en_carrera(usuario, horario.carrera_id):
        return _sin_permiso("rechazado", MENSAJE_OTRA_CARRERA)
    if horario.estado != "En revisión":
        return _base(
            "rechazado",
            horario,
            f"El horario v{horario.version} está en '{horario.estado}'. Solo se rechaza desde 'En revisión'.",
        )
    if not isinstance(observacion, str) or not observacion.strip():
        return _base("rechazado", horario, "La observación es obligatoria y debe ser texto.")
    bloqueo = bloqueo_por_publicacion_posterior(horario, "rechazado")
    if bloqueo:
        return bloqueo
    observacion = observacion.strip()
    horario.estado = "Rechazado"
    horario.observacion = observacion
    horario.save(update_fields=["estado", "observacion"])
    nueva = _abrir_version(horario)
    _auditar(
        usuario,
        nueva,
        "CREAR",
        f"Versión {nueva.version} en Borrador creada al rechazar la v{horario.version}.",
    )
    _auditar(
        usuario,
        horario,
        "RECHAZAR",
        f"Horario {horario.carrera.codigo} ({horario.periodo.codigo}) v{horario.version} rechazado: {observacion}",
    )
    return {
        "rechazado": True,
        "horario_id": horario.pk,
        "version": horario.version,
        "estado": horario.estado,
        "nueva_version_id": nueva.pk,
        "nueva_version": nueva.version,
        "motivo": (
            f"La v{horario.version} quedó Rechazada. "
            f"Se creó la v{nueva.version} en Borrador para corregirla."
        ),
        "total_choques": 0,
        "choques": [],
        "pendientes": [],
    }


@transaction.atomic
def publicar_horario_servicio(*, horario_id: int, usuario=None) -> dict:
    """Publica un Aprobado. El Publicado anterior de la carrera sigue vigente hasta este reemplazo."""
    horario = _cargar(horario_id)
    if horario is None:
        return _no_existe(horario_id, "publicado")
    if usuario is not None and not tiene_rol(usuario, ROLES_PUBLICA):
        return _sin_permiso(
            "publicado",
            "Solo el Coordinador académico puede publicar un horario. La Dirección lo aprueba o lo rechaza.",
        )
    if horario.estado != "Aprobado":
        return _base(
            "publicado",
            horario,
            f"El horario v{horario.version} está en '{horario.estado}'. Solo se publica desde 'Aprobado'.",
        )
    bloqueo = bloqueo_por_publicacion_posterior(horario, "publicado")
    if bloqueo:
        return bloqueo
    bloqueo = _condiciones(horario, "publicar", "publicado")
    if bloqueo:
        return bloqueo
    anterior = (
        Horario.objects.filter(
            periodo_id=horario.periodo_id,
            carrera_id=horario.carrera_id,
            estado="Publicado",
            version__lt=horario.version,
        )
        .order_by("-version")
        .first()
    )
    horario.estado = "Publicado"
    horario.save(update_fields=["estado"])
    _auditar(
        usuario,
        horario,
        "PUBLICAR",
        f"Horario {horario.carrera.codigo} ({horario.periodo.codigo}) v{horario.version} publicado.",
    )
    motivo = f"Horario v{horario.version} publicado."
    if anterior is not None:
        motivo += f" Reemplaza a la v{anterior.version}, que dejó de ser la vigente."
    return {
        "publicado": True,
        "horario_id": horario.pk,
        "version": horario.version,
        "estado": horario.estado,
        "reemplaza_horario_id": anterior.pk if anterior else None,
        "motivo": motivo,
        "total_choques": 0,
        "choques": [],
        "pendientes": [],
    }


@transaction.atomic
def crear_nueva_version_servicio(*, horario_id: int, usuario=None) -> dict:
    """Copia un Publicado a un Borrador nuevo. El publicado no se modifica y sigue vigente."""
    horario = _cargar(horario_id)
    if horario is None:
        return _no_existe(horario_id, "creado")
    if usuario is not None and not tiene_rol(usuario, ROLES_PUBLICA):
        return _sin_permiso(
            "creado",
            "Solo el Coordinador académico puede abrir una nueva versión de un horario publicado.",
        )
    if horario.estado != "Publicado":
        return _base(
            "creado",
            horario,
            f"El horario v{horario.version} está en '{horario.estado}'. "
            "Un horario publicado solo se corrige con una nueva versión.",
        )
    bloqueo = bloqueo_por_publicacion_posterior(horario, "creado")
    if bloqueo:
        return bloqueo
    abierta = (
        Horario.objects.filter(
            periodo_id=horario.periodo_id,
            carrera_id=horario.carrera_id,
            version__gt=horario.version,
            estado__in=ESTADOS_VERSION_ABIERTA,
        )
        .order_by("-version")
        .first()
    )
    if abierta is not None:
        return _base(
            "creado",
            horario,
            f"Ya existe la v{abierta.version} en '{abierta.estado}'. "
            f"La v{horario.version} publicada sigue vigente hasta que esa versión la reemplace.",
        )
    nueva = _abrir_version(horario)
    _auditar(
        usuario,
        nueva,
        "NUEVA_VERSION",
        f"Nueva versión v{nueva.version} en Borrador a partir del publicado v{horario.version}. El publicado sigue vigente.",
    )
    return {
        "creado": True,
        "horario_id": nueva.pk,
        "version": nueva.version,
        "estado": nueva.estado,
        "origen_horario_id": horario.pk,
        "motivo": (
            f"Se creó la v{nueva.version} en Borrador. "
            f"La v{horario.version} publicada sigue vigente hasta que esta se publique."
        ),
        "total_choques": 0,
        "choques": [],
        "pendientes": [],
    }
