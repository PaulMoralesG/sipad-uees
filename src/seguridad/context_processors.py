"""Menú lateral de SIPAD, igual en todas las páginas (plantilla base de SIPAD-48).

Cada opción acepta varios nombres de ruta posibles. Se muestra la primera que
exista, así el menú crece solo cuando se integra cada módulo.
"""
from django.urls import NoReverseMatch, reverse

from disponibilidad.services import obtener_docente_usuario
from seguridad.permisos import ROL_ADMIN, ROLES_CATALOGO, ROLES_REGLAS_LECTURA, tiene_rol

OPCIONES = [
    ("Inicio", ["inicio"]),
    ("Estructura institucional", ["academico:estructura_index"]),
    ("Planes y cursos", ["academico:oferta_index", "academico:plan_list"]),
    ("Período y jornadas", ["academico:periodo_lista"]),
    ("Docentes", ["academico:docente_lista"]),
    ("Disponibilidad", ["disponibilidad:index"]),
    ("Recursos", ["academico:recurso_lista"]),
    ("Demanda", ["demanda:index"]),
    ("Horarios", ["horarios:index", "horarios:generar"]),
    ("Reglas de asignación", ["horarios:reglas_index"]),
    ("Por aprobar", ["horarios:aprobacion_lista"]),
    ("Mi horario", ["horarios:mi_horario"]),
    ("Reportes", ["reportes:index"]),
    ("Usuarios y roles", ["usuarios"]),
]

# Opciones cuyas pantallas exigen un rol; las demás se muestran a todos.
ROLES_POR_OPCION = {
    "Demanda": (*ROLES_CATALOGO, "Director de carrera"),
    "Estructura institucional": ROLES_CATALOGO,
    "Planes y cursos": ROLES_CATALOGO,
    "Período y jornadas": ROLES_CATALOGO,
    "Docentes": ROLES_CATALOGO,
    "Recursos": ROLES_CATALOGO,
    "Usuarios y roles": (ROL_ADMIN,),
    "Horarios": (*ROLES_CATALOGO, "Director de carrera"),
    "Reglas de asignación": ROLES_REGLAS_LECTURA,
    "Por aprobar": ROLES_REGLAS_LECTURA,
    "Mi horario": ("Docente", "Estudiante"),
}


def _resolver(nombres):
    for nombre in nombres:
        try:
            return reverse(nombre)
        except NoReverseMatch:
            continue
    return None


def menu_lateral(request):
    """Entrega las opciones del menú con la activa resaltada."""
    if not getattr(request, "user", None) or not request.user.is_authenticated:
        return {"menu_opciones": []}
    opciones = []
    for etiqueta, nombres in OPCIONES:
        roles = ROLES_POR_OPCION.get(etiqueta)
        if roles and not tiene_rol(request.user, roles):
            continue
        if etiqueta == "Disponibilidad" and not obtener_docente_usuario(request.user):
            continue
        url = _resolver(nombres)
        if url:
            activa = request.path == url if url == "/" else request.path.startswith(url)
            opciones.append({"etiqueta": etiqueta, "url": url, "activa": activa})
    return {"menu_opciones": opciones}
