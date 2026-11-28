from django.contrib.auth import views as auth_views
from django.urls import path

from . import roles, views

urlpatterns = [
    path("", views.inicio, name="inicio"),
    path("login/", auth_views.LoginView.as_view(), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("usuarios/<int:pk>/roles/", roles.asignar_roles, name="asignar_roles"),
]
