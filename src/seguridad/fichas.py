"""Ficha de estudiante: carrera y nivel de una cuenta con rol Estudiante (HU14, SIPAD-153).

Administración la registra desde Usuarios y roles. Con ella, la consulta del horario
publicado queda limitada a la carrera y al nivel del estudiante.
"""
from django import forms
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render

from academico.models import Carrera
from auditoria.services import registrar_auditoria
from seguridad.models import FichaEstudiante, niveles_de_carrera
from seguridad.permisos import ROL_ADMIN, ROL_ESTUDIANTE, exige_rol

User = get_user_model()


class FichaEstudianteForm(forms.Form):
    carrera = forms.ModelChoiceField(
        label="Carrera",
        queryset=Carrera.objects.order_by("nombre"),
        required=False,
        empty_label="Sin ficha",
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    nivel = forms.IntegerField(
        label="Nivel",
        min_value=1,
        required=False,
        widget=forms.NumberInput(attrs={"class": "form-control", "inputmode": "numeric"}),
    )

    def clean(self):
        datos = super().clean()
        carrera = datos.get("carrera")
        nivel = datos.get("nivel")
        if carrera is None and nivel is None:
            return datos
        if carrera is None:
            self.add_error("carrera", "Elige la carrera del estudiante.")
        elif nivel is None:
            if "nivel" not in self.errors:
                self.add_error("nivel", "Indica el nivel del estudiante.")
        else:
            niveles = niveles_de_carrera(carrera.pk)
            if nivel not in niveles:
                disponibles = ", ".join(str(n) for n in niveles) or "ninguno"
                self.add_error(
                    "nivel",
                    f"El nivel {nivel} no existe en los planes de estudio de {carrera.nombre}. "
                    f"Niveles disponibles: {disponibles}.",
                )
        return datos


def _describir(ficha):
    return f"{ficha.carrera.nombre}, nivel {ficha.nivel}" if ficha else "sin ficha"


@exige_rol(ROL_ADMIN)
@transaction.atomic
def ficha_estudiante(request, pk):
    guardando = request.method == "POST"
    usuarios = User.objects.select_for_update() if guardando else User.objects.all()
    usuario = get_object_or_404(usuarios, pk=pk)
    ficha = FichaEstudiante.objects.select_related("carrera").filter(usuario=usuario).first()
    inicial = {"carrera": ficha.carrera_id, "nivel": ficha.nivel} if ficha else {}
    form = FichaEstudianteForm(request.POST if guardando else None, initial=inicial)

    if guardando and form.is_valid():
        carrera = form.cleaned_data["carrera"]
        nivel = form.cleaned_data["nivel"]
        antes = _describir(ficha)
        if carrera is None:
            if ficha is not None:
                ficha.delete()
                registrar_auditoria(
                    request.user, "ficha_estudiante", usuario.pk, "ELIMINAR",
                    f"Ficha de estudiante de {usuario.username} eliminada. Antes: {antes}.",
                )
            messages.success(request, f"{usuario.username} queda sin ficha de estudiante.")
        else:
            accion = "CREAR" if ficha is None else "MODIFICAR"
            cambio = ficha is None or ficha.carrera_id != carrera.pk or ficha.nivel != nivel
            ficha = ficha or FichaEstudiante(usuario=usuario)
            ficha.carrera = carrera
            ficha.nivel = nivel
            ficha.full_clean()
            ficha.save()
            if cambio:
                registrar_auditoria(
                    request.user, "ficha_estudiante", usuario.pk, accion,
                    f"Ficha de estudiante de {usuario.username}. Antes: {antes}. "
                    f"Después: {_describir(ficha)}.",
                )
            messages.success(request, f"Ficha de estudiante de {usuario.username} guardada.")
        return redirect("usuarios")

    return render(request, "seguridad/ficha_estudiante_form.html", {
        "usuario": usuario,
        "form": form,
        "ficha": ficha,
        "es_estudiante": usuario.groups.filter(name=ROL_ESTUDIANTE).exists(),
    })
