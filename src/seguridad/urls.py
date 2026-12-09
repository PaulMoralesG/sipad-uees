from django.contrib.auth import views as auth_views
from django.urls import path, reverse_lazy

from . import fichas, roles, usuarios, views
from .forms import FormularioLogin

urlpatterns = [
    path("", views.inicio, name="inicio"),
    path("login/", auth_views.LoginView.as_view(authentication_form=FormularioLogin), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path(
        "recuperar/",
        auth_views.PasswordResetView.as_view(
            template_name="registration/recuperar.html",
            email_template_name="registration/correo_recuperacion.txt",
            subject_template_name="registration/asunto_recuperacion.txt",
            success_url=reverse_lazy("password_reset_done"),
        ),
        name="password_reset",
    ),
    path("recuperar/enviado/", auth_views.PasswordResetDoneView.as_view(template_name="registration/recuperar_enviado.html"), name="password_reset_done"),
    path(
        "recuperar/<uidb64>/<token>/",
        auth_views.PasswordResetConfirmView.as_view(
            template_name="registration/recuperar_confirmar.html",
            success_url=reverse_lazy("password_reset_complete"),
        ),
        name="password_reset_confirm",
    ),
    path("recuperar/completo/", auth_views.PasswordResetCompleteView.as_view(template_name="registration/recuperar_completo.html"), name="password_reset_complete"),
    path("usuarios/", usuarios.usuario_lista, name="usuarios"),
    path("usuarios/nuevo/", usuarios.usuario_crear, name="usuario_crear"),
    path("usuarios/<int:pk>/editar/", usuarios.usuario_editar, name="usuario_editar"),
    path("usuarios/<int:pk>/desactivar/", usuarios.usuario_desactivar, name="usuario_desactivar"),
    path("usuarios/<int:pk>/roles/", roles.asignar_roles, name="asignar_roles"),
    path("usuarios/<int:pk>/ficha-estudiante/", fichas.ficha_estudiante, name="ficha_estudiante"),
]
