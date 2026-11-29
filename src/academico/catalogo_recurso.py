"""Aulas y laboratorios con capacidad y tipos de uso (SIPAD-95)."""
from django.contrib import messages
from django.db import transaction
from django.db.models import ProtectedError
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.http import urlencode
from django.views.decorators.http import require_POST

from auditoria.services import registrar_auditoria
from seguridad.permisos import ROLES_CATALOGO, exige_rol

from .forms_recurso import RecursoForm, TipoUsoForm
from .models import Campus, Recurso, TipoUso

PLANTILLA_RECURSOS = "academico/recursos/lista.html"


def _formulario(request, titulo, form, destino, entidad, detalle, accion, plantilla="academico/crud_form.html"):
    contexto = _contexto_lista(request) if plantilla == PLANTILLA_RECURSOS else {}
    cancelar_url = reverse(destino) + contexto.get("sufijo_filtros", "")
    if request.method == "POST" and form.is_valid():
        objeto = form.save()
        registrar_auditoria(request.user, entidad, objeto.pk, accion, detalle(objeto))
        messages.success(request, "Registro guardado.")
        return redirect(cancelar_url)
    if plantilla == PLANTILLA_RECURSOS:
        recurso_id = form.instance.pk
        foco = f"editar-recurso-{recurso_id}" if recurso_id else "nuevo-recurso"
        contexto["cerrar_modal_url"] = f"{cancelar_url}#foco-{foco}"
    contexto.update(form=form, titulo=titulo, cancelar_url=cancelar_url)
    return render(request, plantilla, contexto)


def _contexto_lista(request):
    q = request.GET.get("q", "").strip()
    campus_id = request.GET.get("campus", "").strip()
    recursos = Recurso.objects.select_related("campus").prefetch_related("tipos_uso").order_by("campus__nombre", "codigo")
    if q:
        recursos = recursos.filter(codigo__icontains=q)
    if campus_id.isdecimal():
        recursos = recursos.filter(campus_id=campus_id)
    filtros = urlencode({clave: valor for clave, valor in {"q": q, "campus": campus_id}.items() if valor})
    return {
        "recursos": recursos,
        "campus_list": Campus.objects.order_by("nombre"),
        "q": q,
        "campus_id": campus_id,
        "sufijo_filtros": f"?{filtros}" if filtros else "",
    }


@exige_rol(*ROLES_CATALOGO)
def recurso_lista(request):
    return render(request, PLANTILLA_RECURSOS, _contexto_lista(request))


@exige_rol(*ROLES_CATALOGO)
@transaction.atomic
def recurso_crear(request):
    form = RecursoForm(request.POST if request.method == "POST" else None)
    return _formulario(request, "Registrar recurso", form, "academico:recurso_lista", "recurso", lambda r: f"Creado recurso {r.codigo}", "CREAR", PLANTILLA_RECURSOS)


@exige_rol(*ROLES_CATALOGO)
@transaction.atomic
def recurso_editar(request, pk):
    recurso = get_object_or_404(Recurso, pk=pk)
    form = RecursoForm(request.POST if request.method == "POST" else None, instance=recurso)
    return _formulario(request, f"Editar recurso {recurso.codigo}", form, "academico:recurso_lista", "recurso", lambda r: f"Actualizado recurso {r.codigo}", "MODIFICAR", PLANTILLA_RECURSOS)


@exige_rol(*ROLES_CATALOGO)
@require_POST
@transaction.atomic
def recurso_eliminar(request, pk):
    recurso = get_object_or_404(Recurso, pk=pk)
    try:
        recurso.delete()
    except ProtectedError:
        messages.error(request, "No se puede eliminar el recurso porque está usado en un horario.")
        return redirect("academico:recurso_lista")
    messages.success(request, "Recurso eliminado.")
    return redirect("academico:recurso_lista")


@exige_rol(*ROLES_CATALOGO)
@transaction.atomic
def tipo_uso_crear(request):
    form = TipoUsoForm(request.POST if request.method == "POST" else None)
    return _formulario(request, "Registrar tipo de uso", form, "academico:recurso_lista", "tipo_uso", lambda t: f"Creado tipo de uso {t.nombre}", "CREAR")
