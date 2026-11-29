"""Asignación de uno o varios roles a un usuario (HU02, SIPAD-67)."""
from django import forms
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render

from auditoria.services import registrar_auditoria
from seguridad.permisos import ROL_ADMIN, exige_rol

User = get_user_model()


class RolesForm(forms.Form):
    grupos = forms.ModelMultipleChoiceField(
        queryset=Group.objects.order_by("name"),
        required=False,
        widget=forms.CheckboxSelectMultiple(attrs={"class": "form-check-input"}),
    )


@exige_rol(ROL_ADMIN)
@transaction.atomic
def asignar_roles(request, pk):
    guardando = request.method == "POST"
    usuarios = User.objects.select_for_update() if guardando else User.objects.all()
    usuario = get_object_or_404(usuarios, pk=pk)
    anteriores = set(usuario.groups.values_list("name", flat=True))
    form = RolesForm(request.POST if guardando else None, initial={"grupos": usuario.groups.all()})
    if guardando and form.is_valid():
        grupos = list(form.cleaned_data["grupos"])
        nuevos = {grupo.name for grupo in grupos}
        if usuario.pk == request.user.pk and not request.user.is_superuser and ROL_ADMIN not in nuevos:
            form.add_error("grupos", "Debes conservar el rol Administrador en tu propia cuenta.")
        else:
            if anteriores != nuevos:
                usuario.groups.set(grupos)
                registrar_auditoria(
                    request.user, "usuario", usuario.pk, "MODIFICAR",
                    f"Roles de {usuario.username}. Antes: {', '.join(sorted(anteriores)) or 'ninguno'}. "
                    f"Después: {', '.join(sorted(nuevos)) or 'ninguno'}.",
                )
            messages.success(request, f"Roles de {usuario.username} actualizados.")
            return redirect("asignar_roles", pk=usuario.pk)
    return render(request, "seguridad/roles_form.html", {
        "usuario": usuario,
        "form": form,
    })
