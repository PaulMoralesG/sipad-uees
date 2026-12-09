"""Comprueba roles de SIPAD. Los roles son grupos de Django y un usuario puede tener varios."""
from dataclasses import dataclass
from functools import wraps

from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import PermissionDenied
from django.urls import reverse

ROL_ADMIN = "Administrador"
ROLES_REGLAS_LECTURA = ("Administrador", "Coordinador académico", "Director de carrera")
ROLES_REGLAS_ESCRITURA = ("Administrador", "Coordinador académico")
ROLES_CATALOGO = ("Administrador", "Coordinador académico")
ROL_ESTUDIANTE = "Estudiante"
ROLES_HORARIO_PUBLICADO = (*ROLES_CATALOGO, "Docente", ROL_ESTUDIANTE)
# Quien además tiene alguno de estos roles consulta el horario publicado sin el límite
# de carrera y nivel del estudiante (se aplica el rol más amplio).
ROLES_CONSULTA_SIN_LIMITE = (*ROLES_CATALOGO, "Docente")


def tiene_rol(user, nombres):
    if not getattr(user, "is_authenticated", False):
        return False
    if user.is_superuser:
        return True
    return user.groups.filter(name__in=nombres).exists()


ROLES_SIN_LIMITE_DE_CARRERA = ("Administrador", "Coordinador académico")


def carreras_del_usuario(user):
    """Ids de las carreras que puede ver y decidir, o ``None`` si no tiene límite.

    Administración, Coordinación académica y superusuarios ven todas. Un Director de
    carrera solo ve las que tiene asignadas (``CarreraAsignada``); sin ninguna, no ve nada.
    """
    if user.is_superuser or user.groups.filter(name__in=ROLES_SIN_LIMITE_DE_CARRERA).exists():
        return None
    return set(user.carreras_asignadas.values_list("carrera_id", flat=True))


def puede_en_carrera(user, carrera_id):
    carreras = carreras_del_usuario(user)
    return carreras is None or carrera_id in carreras


def puede_decidir_horario_en_carrera(user, carrera_id):
    """Administración puede decidir en todas las carreras y Dirección en las asignadas."""
    return tiene_rol(user, (ROL_ADMIN,)) or (
        tiene_rol(user, ("Director de carrera",))
        and user.carreras_asignadas.filter(carrera_id=carrera_id).exists()
    )


@dataclass(frozen=True)
class AlcanceEstudiante:
    """Carrera, nivel y cursos que un estudiante puede consultar (HU14 / SIPAD-153).

    ``carrera_id`` es ``None`` cuando la cuenta todavía no tiene ficha: en ese caso
    no puede consultar ningún horario.
    """

    carrera_id: int | None = None
    nivel: int | None = None
    cursos_ids: frozenset = frozenset()

    @property
    def tiene_ficha(self):
        return self.carrera_id is not None


def alcance_estudiante(user):
    """Límite de consulta del horario publicado para el rol Estudiante.

    Devuelve ``None`` si el usuario no tiene límite: no es estudiante, es superusuario
    o también tiene un rol más amplio (Administrador, Coordinador académico o Docente).
    Para un estudiante devuelve su ``AlcanceEstudiante``, vacío si no tiene ficha.
    """
    if not getattr(user, "is_authenticated", False) or user.is_superuser:
        return None
    roles = set(user.groups.values_list("name", flat=True))
    if ROL_ESTUDIANTE not in roles or roles.intersection(ROLES_CONSULTA_SIN_LIMITE):
        return None

    from academico.models import PlanEstudioCurso

    from .models import FichaEstudiante

    ficha = FichaEstudiante.objects.filter(usuario=user).first()
    if ficha is None:
        return AlcanceEstudiante()
    cursos = PlanEstudioCurso.objects.filter(
        plan__carrera_id=ficha.carrera_id, nivel=ficha.nivel,
    ).values_list("curso_id", flat=True)
    return AlcanceEstudiante(ficha.carrera_id, ficha.nivel, frozenset(cursos))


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
