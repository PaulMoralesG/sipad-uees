"""Seguridad y acceso (HU01, HU02). Responsable: Christian Cela.

Base incluida: inicio de sesión con usuarios de Django y roles como grupos.
Pendiente para HU01: bloqueo tras 5 intentos fallidos y recuperación de contraseña.
"""
from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from seguridad.context_processors import opcion_habilitada, url_de_opcion

# (nombre, descripción, ruta, responsable, opción del menú lateral cuyo criterio de visibilidad aplica)
# La opción None usa el acceso al sitio de administración de Django.
MODULOS = [
    ("Datos académicos", "Carreras, planes, cursos, períodos, docentes y aulas", "/academico/estructura/", "Cristian Mejía", "Estructura institucional"),
    ("Disponibilidad docente", "Franjas disponibles por período", "/disponibilidad/", "Edwin Baque", "Disponibilidad"),
    ("Demanda académica", "Paralelos a abrir por curso", "/demanda/", "Edwin Baque", "Demanda"),
    ("Horarios", "Generación, choques, aprobación y publicación", "/horarios/", "Wilson Muñoz / Steven Montenegro", "Horarios"),
    ("Reportes", "Carga horaria, costos e indicadores", "#", "Steven Montenegro", "Reportes"),
    ("Auditoría", "Bitácora de cambios", "/admin/auditoria/", "Christian Cela", None),
]


def modulos_visibles(user):
    """Tarjetas de Inicio con el mismo criterio que el menú lateral: solo lo que la cuenta puede abrir.

    Con varios roles se muestra la unión de lo habilitado por cada uno.
    """
    visibles = []
    for nombre, descripcion, url, responsable, opcion in MODULOS:
        if opcion is None:
            habilitado = user.is_active and user.is_staff and user.has_perm("auditoria.view_auditoria")
        else:
            habilitado = opcion_habilitada(user, opcion) and url_de_opcion(opcion) is not None
        if habilitado:
            visibles.append((nombre, descripcion, url, responsable))
    return visibles


@login_required
def inicio(request):
    roles = list(request.user.groups.values_list("name", flat=True))
    contexto = {"modulos": modulos_visibles(request.user), "roles": roles}
    if not contexto["modulos"] and opcion_habilitada(request.user, "Mi horario"):
        contexto["mi_horario_url"] = url_de_opcion("Mi horario")
    return render(request, "inicio.html", contexto)
