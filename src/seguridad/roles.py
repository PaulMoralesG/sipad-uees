"""Asignación de uno o varios roles a un usuario (HU02, SIPAD-67)."""
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.shortcuts import get_object_or_404, redirect, render

from seguridad.permisos import ROL_ADMIN, exige_rol

User = get_user_model()


@exige_rol(ROL_ADMIN)
def asignar_roles(request, pk):
    usuario = get_object_or_404(User, pk=pk)
    if request.method == "POST":
        usuario.groups.set(Group.objects.filter(pk__in=request.POST.getlist("grupos")))
        messages.success(request, f"Roles de {usuario.username} actualizados.")
        return redirect("asignar_roles", pk=usuario.pk)
    return render(request, "seguridad/roles_form.html", {
        "usuario": usuario,
        "grupos": Group.objects.order_by("name"),
        "seleccionados": set(usuario.groups.values_list("pk", flat=True)),
    })
