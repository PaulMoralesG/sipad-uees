"""Comprueba roles de SIPAD. Los roles son grupos de Django y un usuario puede tener varios."""
from functools import wraps

from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import PermissionDenied
from django.urls import reverse

ROL_ADMIN = "Administrador"
ROLES_REGLAS_LECTURA = ("Administrador", "Coordinador académico", "Director de carrera")
ROLES_REGLAS_ESCRITURA = ("Administrador", "Coordinador académico")
ROLES_CATALOGO = ("Administrador", "Coordinador académico")
ROLES_HORARIO_PUBLICADO = (*ROLES_CATALOGO, "Docente", "Estudiante")


def tiene_rol(user, nombres):
    if not getattr(user, "is_authenticated", False):
        return False
    if user.is_superuser:
        return True
    return user.groups.filter(name__in=nombres).exists()


def exige_rol(*nombres):
    """Deja pasar solo a quien tiene alguno de los roles. El resto recibe 403."""

    def decorador(vista):
        @wraps(vista)
        def _envuelta(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect_to_login(request.get_full_path(), login_url=reverse("login"))
            if not tiene_rol(request.user, nombres):
                raise PermissionDenied("Tu rol no puede realizar esta acción.")
            return vista(request, *args, **kwargs)

        return _envuelta

    return decorador
