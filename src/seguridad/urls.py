from django.contrib.auth import views as auth_views
from django.urls import path

from . import usuarios, views

urlpatterns = [
    path("", views.inicio, name="inicio"),
    path("login/", auth_views.LoginView.as_view(), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("usuarios/", usuarios.usuario_lista, name="usuarios"),
    path("usuarios/nuevo/", usuarios.usuario_crear, name="usuario_crear"),
    path("usuarios/<int:pk>/editar/", usuarios.usuario_editar, name="usuario_editar"),
    path("usuarios/<int:pk>/desactivar/", usuarios.usuario_desactivar, name="usuario_desactivar"),
]
