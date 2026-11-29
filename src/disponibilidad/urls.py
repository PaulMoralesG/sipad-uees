from django.urls import path
from . import views

app_name = "disponibilidad"

urlpatterns = [
    path("", views.mi_disponibilidad_index, name="index"),
    path("nueva/", views.franja_crear, name="franja_crear"),
    path("<int:pk>/editar/", views.franja_editar, name="franja_editar"),
    path("<int:pk>/eliminar/", views.franja_eliminar, name="franja_eliminar"),
]