"""Servicios de negocio para demanda académica y generación de paralelos (HU09 / SIPAD-31)."""
from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models.deletion import ProtectedError

from auditoria.services import registrar_auditoria
from horarios.models import AsignacionHorario

from .models import Demanda, Paralelo


def generar_codigo_paralelo(numero: int) -> str:
    """Genera el código estándar de paralelo (P01, P02, ..., P100)."""
    return f"P{numero:02d}"


def _validar_valores_demanda(num_paralelos: int, cupo: int) -> None:
    errores = {}
    if num_paralelos is None or num_paralelos <= 0:
        errores["num_paralelos"] = "El número de paralelos debe ser mayor que cero."
    if cupo is None or cupo <= 0:
        errores["cupo"] = "El cupo por paralelo debe ser mayor que cero."
    if errores:
        raise ValidationError(errores)


@transaction.atomic
def registrar_demanda_con_paralelos(
    *,
    periodo,
    curso,
    carrera,
    jornada,
    campus,
    num_paralelos: int,
    cupo: int,
    usuario=None,
) -> Demanda:
    """Registra una demanda académica y genera automáticamente sus P01..Pnn paralelos."""
    _validar_valores_demanda(num_paralelos, cupo)

    if periodo.estado == "Cerrado":
        raise ValidationError({"periodo": f"El período '{periodo}' está cerrado y no admite carga de demanda."})

    if Demanda.objects.filter(
        periodo=periodo,
        curso=curso,
        carrera=carrera,
        jornada=jornada,
        campus=campus,
    ).exists():
        raise ValidationError(
            "Ya existe una demanda registrada para la misma combinación de período, curso, carrera, jornada y campus."
        )

    demanda = Demanda(
        periodo=periodo,
        curso=curso,
        carrera=carrera,
        jornada=jornada,
        campus=campus,
        num_paralelos=num_paralelos,
        cupo=cupo,
    )
    demanda.full_clean()
    demanda.save()

    paralelos = [
        Paralelo(
            demanda=demanda,
            codigo=generar_codigo_paralelo(indice),
            cupo=cupo,
        )
        for indice in range(1, num_paralelos + 1)
    ]
    Paralelo.objects.bulk_create(paralelos)

    if usuario is not None:
        registrar_auditoria(
            usuario,
            "demanda",
            demanda.pk,
            "CREAR",
            f"Registrada demanda {curso.codigo} ({carrera.codigo} - {periodo.codigo}) con {num_paralelos} paralelo(s) de cupo {cupo}",
        )

    return demanda


@transaction.atomic
def actualizar_demanda_con_paralelos(
    demanda: Demanda,
    *,
    periodo,
    curso,
    carrera,
    jornada,
    campus,
    num_paralelos: int,
    cupo: int,
    usuario=None,
) -> Demanda:
    """Actualiza la demanda y sincroniza sus paralelos respetando los ya asignados en horarios."""
    _validar_valores_demanda(num_paralelos, cupo)

    if periodo.estado == "Cerrado":
        raise ValidationError({"periodo": f"El período '{periodo}' está cerrado y no admite modificaciones."})

    duplicada = (
        Demanda.objects.filter(
            periodo=periodo,
            curso=curso,
            carrera=carrera,
            jornada=jornada,
            campus=campus,
        )
        .exclude(pk=demanda.pk)
        .exists()
    )
    if duplicada:
        raise ValidationError(
            "Ya existe otra demanda registrada para esa combinación de período, curso, carrera, jornada y campus."
        )

    cupo_previo = Demanda.objects.select_for_update().values_list("cupo", flat=True).get(pk=demanda.pk)
    demanda.periodo = periodo
    demanda.curso = curso
    demanda.carrera = carrera
    demanda.jornada = jornada
    demanda.campus = campus
    demanda.num_paralelos = num_paralelos
    demanda.cupo = cupo
    demanda.full_clean()
    demanda.save()

    paralelos_existentes = list(demanda.paralelos.order_by("codigo", "pk"))
    cantidad_actual = len(paralelos_existentes)

    # Actualizar cupo de los paralelos que se conservan
    if cupo_previo != cupo:
        conservar = paralelos_existentes[:num_paralelos]
        Paralelo.objects.filter(pk__in=[paralelo.pk for paralelo in conservar]).update(cupo=cupo)

    if num_paralelos > cantidad_actual:
        codigos_usados = {p.codigo for p in paralelos_existentes}
        nuevos = []
        siguiente = 1
        while len(nuevos) < (num_paralelos - cantidad_actual):
            codigo = generar_codigo_paralelo(siguiente)
            siguiente += 1
            if codigo not in codigos_usados:
                codigos_usados.add(codigo)
                nuevos.append(Paralelo(demanda=demanda, codigo=codigo, cupo=cupo))
        Paralelo.objects.bulk_create(nuevos)

    elif num_paralelos < cantidad_actual:
        sobrantes = paralelos_existentes[num_paralelos:]
        sobrantes_ids = [p.pk for p in sobrantes]
        if AsignacionHorario.objects.filter(paralelo_id__in=sobrantes_ids).exists():
            raise ValidationError(
                {
                    "num_paralelos": (
                        "No se puede reducir el número de paralelos porque alguno de los paralelos sobrantes "
                        "ya tiene bloques asignados en un horario."
                    )
                }
            )
        Paralelo.objects.filter(pk__in=sobrantes_ids).delete()

    if usuario is not None:
        registrar_auditoria(
            usuario,
            "demanda",
            demanda.pk,
            "MODIFICAR",
            f"Actualizada demanda {curso.codigo} ({carrera.codigo} - {periodo.codigo}) a {num_paralelos} paralelo(s) de cupo {cupo}",
        )

    return demanda


@transaction.atomic
def eliminar_demanda(demanda: Demanda, usuario=None) -> tuple[bool, str]:
    """Elimina una demanda y sus paralelos si no tienen asignaciones de horario."""
    if AsignacionHorario.objects.filter(paralelo__demanda=demanda).exists():
        return (
            False,
            f"No se puede eliminar la demanda de '{demanda.curso}' porque sus paralelos ya tienen horarios asignados.",
        )
    try:
        did = demanda.pk
        etiqueta = str(demanda)
        demanda.delete()
        if usuario is not None:
            registrar_auditoria(usuario, "demanda", did, "ELIMINAR", f"Eliminada demanda {etiqueta}")
        return True, f"Demanda '{etiqueta}' y sus paralelos eliminados correctamente."
    except ProtectedError:
        return (
            False,
            f"No se puede eliminar la demanda '{demanda}' porque tiene registros asociados.",
        )
