"""Alta, edición y desactivación de usuarios (HU02, SIPAD-66)."""
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Q
from django.forms import BooleanField, CharField, EmailField, Form, PasswordInput
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from auditoria.services import registrar_auditoria
from seguridad.permisos import ROL_ADMIN, ROL_ESTUDIANTE, exige_rol

User = get_user_model()


class UsuarioForm(Form):
    username = CharField(label="Usuario institucional", max_length=150)
    first_name = CharField(label="Nombres", max_length=150, required=False)
    last_name = CharField(label="Apellidos", max_length=150, required=False)
    email = EmailField(label="Correo institucional")
    password = CharField(label="Contraseña", required=False, widget=PasswordInput)
    password2 = CharField(label="Confirmar contraseña", required=False, widget=PasswordInput)
    is_active = BooleanField(label="Cuenta activa", required=False, initial=True)

    def __init__(self, *args, usuario=None, permitir_cambio_estado=True, **kwargs):
        self.usuario = usuario
        super().__init__(*args, **kwargs)
        if usuario is None:
            self.fields["password"].required = True
            self.fields["password2"].required = True
            return
        self.fields["username"].initial = usuario.username
        self.fields["first_name"].initial = usuario.first_name
        self.fields["last_name"].initial = usuario.last_name
        self.fields["email"].initial = usuario.email
        self.fields["is_active"].initial = usuario.is_active
        if not permitir_cambio_estado:
            self.fields["is_active"].disabled = True
            self.fields["is_active"].help_text = "Tu cuenta debe conservar el acceso."
        self.fields["password"].help_text = "Déjala en blanco para conservar la contraseña actual."

    def clean_username(self):
        username = self.cleaned_data["username"].strip()
        registrados = User.objects.filter(username__iexact=username)
        if self.usuario is not None:
            registrados = registrados.exclude(pk=self.usuario.pk)
        if registrados.exists():
            raise ValidationError("Ya existe un usuario con ese nombre.")
        return username

    def clean_email(self):
        return self.cleaned_data["email"].strip().lower()

    def clean(self):
        datos = super().clean()
        clave = datos.get("password") or ""
        confirmacion = datos.get("password2") or ""
        if clave or confirmacion or self.usuario is None:
            if clave != confirmacion:
                raise ValidationError("Las contraseñas no coinciden.")
            if clave:
                validate_password(clave, self.usuario or User(username=datos.get("username", "")))
        correo = datos.get("email")
        if correo and datos.get("is_active"):
            # Una cuenta activa no puede compartir correo con otra activa: la ficha docente
            # se enlaza por correo y un duplicado le quita el acceso al docente original.
            en_uso = User.objects.filter(email__iexact=correo, is_active=True)
            if self.usuario is not None:
                en_uso = en_uso.exclude(pk=self.usuario.pk)
            if en_uso.exists():
                self.add_error("email", "Ya existe otra cuenta activa con ese correo institucional.")
        return datos

    def guardar(self):
        usuario = self.usuario or User()
        usuario.username = self.cleaned_data["username"]
        usuario.first_name = self.cleaned_data["first_name"]
        usuario.last_name = self.cleaned_data["last_name"]
        usuario.email = self.cleaned_data["email"]
        usuario.is_active = self.cleaned_data["is_active"]
        clave = self.cleaned_data.get("password")
        if clave:
            usuario.set_password(clave)
        usuario.save()
        return usuario


@exige_rol(ROL_ADMIN)
def usuario_lista(request):
    q = request.GET.get("q", "").strip()
    usuarios = (
        User.objects.prefetch_related("groups")
        .select_related("ficha_estudiante__carrera")
        .order_by("username")
    )
    for palabra in q.split():
        usuarios = usuarios.filter(
            Q(username__icontains=palabra) | Q(first_name__icontains=palabra) | Q(last_name__icontains=palabra)
        )
    usuarios = list(usuarios)
    for usuario in usuarios:
        # La ficha de estudiante (SIPAD-153) se ofrece a quien tiene el rol o ya tiene una ficha.
        usuario.ficha = getattr(usuario, "ficha_estudiante", None)
        usuario.es_estudiante = any(grupo.name == ROL_ESTUDIANTE for grupo in usuario.groups.all())
    return render(request, "seguridad/usuarios_lista.html", {"usuarios": usuarios, "q": q})


@exige_rol(ROL_ADMIN)
@transaction.atomic
def usuario_crear(request):
    form = UsuarioForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        usuario = form.guardar()
        registrar_auditoria(request.user, "usuario", usuario.pk, "CREAR", f"Creado usuario {usuario.username}")
        messages.success(request, f"Usuario {usuario.username} creado.")
        return redirect("usuarios")
    return render(request, "seguridad/usuario_form.html", {
        "form": form, "titulo": "Registrar usuario", "cancelar_url": reverse("usuarios"),
    })


@exige_rol(ROL_ADMIN)
@transaction.atomic
def usuario_editar(request, pk):
    guardando = request.method == "POST"
    usuarios = User.objects.select_for_update() if guardando else User.objects.all()
    usuario = get_object_or_404(usuarios, pk=pk)
    form = UsuarioForm(
        request.POST if guardando else None,
        usuario=usuario,
        permitir_cambio_estado=usuario.pk != request.user.pk,
    )
    if guardando and form.is_valid():
        estaba_activo = usuario.is_active
        guardado = form.guardar()
        accion = "MODIFICAR"
        evento = "Actualizado"
        if estaba_activo and not guardado.is_active:
            accion = "DESACTIVAR"
            evento = "Desactivado"
        elif not estaba_activo and guardado.is_active:
            evento = "Reactivado"
        registrar_auditoria(request.user, "usuario", guardado.pk, accion, f"{evento} usuario {guardado.username}")
        messages.success(request, f"Usuario {guardado.username} actualizado.")
        return redirect("usuarios")
    return render(request, "seguridad/usuario_form.html", {
        "form": form, "titulo": f"Editar usuario {usuario.username}", "cancelar_url": reverse("usuarios"),
    })


@exige_rol(ROL_ADMIN)
@require_POST
@transaction.atomic
def usuario_desactivar(request, pk):
    usuario = get_object_or_404(User.objects.select_for_update(), pk=pk)
    if usuario.pk == request.user.pk:
        messages.error(request, "No puedes desactivar tu propia cuenta.")
        return redirect("usuarios")
    if usuario.is_active:
        usuario.is_active = False
        usuario.save(update_fields=["is_active"])
        registrar_auditoria(request.user, "usuario", usuario.pk, "DESACTIVAR", f"Desactivado usuario {usuario.username}")
    messages.success(request, f"Usuario {usuario.username} desactivado.")
    return redirect("usuarios")
