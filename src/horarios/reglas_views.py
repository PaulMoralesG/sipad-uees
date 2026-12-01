from django.contrib import messages
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from seguridad.permisos import ROLES_REGLAS_ESCRITURA, ROLES_REGLAS_LECTURA, exige_rol, tiene_rol

from .forms import ReglaAsignacionForm
from .models import ReglaAsignacion
from .services import alternar_estado_regla_servicio


@exige_rol(*ROLES_REGLAS_LECTURA)
def reglas_asignacion_view(request, regla_id: int | None = None):
    """Pantalla para parametrizar prioridades y restricciones del generador sin tocar código (HU16 / RF17)."""
    from auditoria.services import registrar_auditoria

    puede_editar = tiene_rol(request.user, ROLES_REGLAS_ESCRITURA)
    if not puede_editar and (request.method == "POST" or regla_id is not None):
        raise PermissionDenied

    regla_editando = None
    if regla_id is not None:
        regla_editando = get_object_or_404(ReglaAsignacion, pk=regla_id)

    if request.method == "POST":
        form = ReglaAsignacionForm(request.POST, instance=regla_editando)
        if form.is_valid():
            es_nueva = form.instance.pk is None
            regla = form.save()
            registrar_auditoria(
                request.user,
                "regla_asignacion",
                regla.pk,
                "CREAR" if es_nueva else "MODIFICAR",
                f"Parametrización de regla {regla} (activa={regla.activa}).",
            )
            messages.success(
                request,
                f"Regla '{regla.codigo}' guardada correctamente. Los cambios aplicarán en la siguiente generación de horario.",
            )
            return redirect("horarios:reglas_index")
    else:
        form = ReglaAsignacionForm(instance=regla_editando)

    reglas = list(
        ReglaAsignacion.objects.select_related("periodo", "carrera")
        .order_by("codigo", "periodo__codigo", "carrera__nombre", "id")
    )

    return render(
        request,
        "horarios/reglas.html",
        {
            "form": form,
            "regla_editando": regla_editando,
            "reglas": reglas,
            "puede_editar": puede_editar,
        },
    )


@exige_rol(*ROLES_REGLAS_ESCRITURA)
@require_POST
def guardar_reglas_view(request):
    """Guarda en bloque el valor, la prioridad y el estado de todas las reglas (HU16 / RF17).

    Un único botón 'Guardar' aplica los cambios de toda la tabla. Cada regla se valida
    según su tipo de valor; si alguna es inválida se informa y no se guarda esa fila.
    """
    from auditoria.services import registrar_auditoria

    prioridades_validas = {clave for clave, _ in ReglaAsignacion.PRIORIDADES}
    reglas = list(ReglaAsignacion.objects.all())
    guardadas = 0
    errores = []

    with transaction.atomic():
        for regla in reglas:
            prefijo = f"regla_{regla.pk}"
            valor = request.POST.get(f"{prefijo}_valor", regla.valor)
            prioridad = request.POST.get(f"{prefijo}_prioridad", regla.prioridad)
            activa = f"{prefijo}_activa" in request.POST

            regla.valor = valor.strip() if isinstance(valor, str) else valor
            regla.prioridad = prioridad if prioridad in prioridades_validas else regla.prioridad
            regla.activa = activa

            try:
                regla.full_clean()
            except ValidationError as error:
                errores.append(f"'{regla.nombre}': {' '.join(error.messages)}")
                continue

            regla.save(update_fields=["valor", "prioridad", "activa"])
            registrar_auditoria(
                request.user,
                "regla_asignacion",
                regla.pk,
                "MODIFICAR",
                f"Guardado masivo: {regla} (prioridad={regla.prioridad}, activa={regla.activa}).",
            )
            guardadas += 1

    if errores:
        messages.error(request, "No se guardaron algunas reglas: " + " | ".join(errores))
    if guardadas:
        messages.success(
            request,
            f"Reglas guardadas. Se aplicarán en la próxima generación de horario.",
        )
    return redirect("horarios:reglas_index")


@exige_rol(*ROLES_REGLAS_ESCRITURA)
@require_POST
def toggle_regla_asignacion_view(request, regla_id: int):
    """Activa o desactiva una regla del generador sin cambiar código (HU16 / RF17)."""
    res = alternar_estado_regla_servicio(regla_id=regla_id, usuario=request.user)
    if res["actualizada"]:
        messages.success(request, res["motivo"])
    else:
        messages.error(request, res["motivo"])
    return redirect("horarios:reglas_index")
