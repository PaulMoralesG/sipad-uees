from django.contrib.auth import views as auth_views
from django.urls import path

from . import views
from .forms import FormularioLogin

urlpatterns = [
    path("", views.inicio, name="inicio"),
    path("login/", auth_views.LoginView.as_view(authentication_form=FormularioLogin), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
]
