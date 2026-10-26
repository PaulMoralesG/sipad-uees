"""Seguridad y acceso (HU01, HU02). Responsable: Christian Cela.

Base incluida: inicio de sesión con usuarios de Django y roles como grupos.
Pendiente para HU01: bloqueo tras 5 intentos fallidos y recuperación de contraseña.
"""
from django.contrib.auth.decorators import login_required
from django.shortcuts import render

MODULOS = [
    ("Datos académicos", "Carreras, planes, cursos, períodos, docentes y aulas", "/admin/academico/", "Cristian Mejía"),
    ("Disponibilidad docente", "Franjas disponibles por período", "/admin/disponibilidad/", "Edwin Baque"),
    ("Demanda académica", "Paralelos a abrir por curso", "/admin/demanda/", "Edwin Baque"),
    ("Horarios", "Generación, choques, aprobación y publicación", "/admin/horarios/", "Carlos Cabrera / Steven Montenegro"),
    ("Reportes", "Carga horaria, costos e indicadores", "#", "Steven Montenegro"),
    ("Auditoría", "Bitácora de cambios", "/admin/auditoria/", "Wilson Muñoz"),
]


@login_required
def inicio(request):
    roles = list(request.user.groups.values_list("name", flat=True))
    return render(request, "inicio.html", {"modulos": MODULOS, "roles": roles})
