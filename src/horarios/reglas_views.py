from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from seguridad.permisos import ROLES_REGLAS_ESCRITURA, ROLES_REGLAS_LECTURA, exige_rol, tiene_rol

from .forms import ReglaAsignacionForm
from .models import ReglaAsignacion
from .services import cambiar_estado_regla_servicio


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
def toggle_regla_asignacion_view(request, regla_id: int):
    """Activa o desactiva una regla del generador sin cambiar código (HU16 / RF17)."""
    estado = request.POST.get("activa")
    if estado not in ("0", "1"):
        messages.error(request, "Selecciona si quieres activar o desactivar la regla.")
        return redirect("horarios:reglas_index")
    res = cambiar_estado_regla_servicio(regla_id=regla_id, activa=estado == "1", usuario=request.user)
    if res["actualizada"]:
        messages.success(request, res["motivo"])
    else:
        messages.error(request, res["motivo"])
    return redirect("horarios:reglas_index")
