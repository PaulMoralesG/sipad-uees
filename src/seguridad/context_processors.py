"""Menú lateral de SIPAD, igual en todas las páginas (plantilla base de SIPAD-48).

Cada opción acepta varios nombres de ruta posibles. Se muestra la primera que
exista, así el menú crece solo cuando se integra cada módulo.
"""
from django.urls import NoReverseMatch, reverse

from disponibilidad.services import obtener_docente_usuario
from seguridad.permisos import ROL_ADMIN, ROLES_CATALOGO, ROLES_HORARIO_PUBLICADO, ROLES_REGLAS_LECTURA, tiene_rol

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
    "Mi horario": ROLES_HORARIO_PUBLICADO,
}


def _resolver(nombres):
    for nombre in nombres:
        try:
            return reverse(nombre)
        except NoReverseMatch:
            continue
    return None


def opcion_habilitada(user, etiqueta):
    """Dice si la cuenta puede ver la opción por rol y, en Disponibilidad, por ficha docente."""
    roles = ROLES_POR_OPCION.get(etiqueta)
    if roles and not tiene_rol(user, roles):
        return False
    if etiqueta == "Disponibilidad" and not obtener_docente_usuario(user):
        return False
    return True


def url_de_opcion(etiqueta):
    """Ruta de la opción del menú, o None si su módulo aún no existe."""
    for nombre, nombres in OPCIONES:
        if nombre == etiqueta:
            return _resolver(nombres)
    return None


def _coincide(path, url):
    """La ruta pertenece a la opción: Inicio solo exacta; las demás, por prefijo."""
    return path == url if url == "/" else path.startswith(url)


def url_activa(path, urls):
    """La URL de opción más específica que contiene la ruta, o None (SIPAD-155).

    Varias opciones cuelgan de /horarios/ (Reglas de asignación, Por aprobar, Mi horario).
    Se elige la coincidencia más larga para que solo quede resaltada una opción.
    """
    candidatas = [url for url in urls if url and _coincide(path, url)]
    return max(candidatas, key=len, default=None)


def menu_lateral(request):
    """Entrega las opciones del menú con la activa resaltada."""
    if not getattr(request, "user", None) or not request.user.is_authenticated:
        return {"menu_opciones": []}
    urls = {etiqueta: _resolver(nombres) for etiqueta, nombres in OPCIONES}
    # Se compara con todas las opciones, también las ocultas por rol, para que una ruta
    # más específica nunca termine resaltando a la opción padre.
    activa = url_activa(request.path, urls.values())
    opciones = []
    for etiqueta, _nombres in OPCIONES:
        url = urls[etiqueta]
        if url and opcion_habilitada(request.user, etiqueta):
            opciones.append({"etiqueta": etiqueta, "url": url, "activa": url == activa})
    return {"menu_opciones": opciones}
