"""SIPAD: views.py - Vistas de la aplicación academico."""
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db import transaction, IntegrityError
from django.db.models import Count, Prefetch, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST
from django.views.generic import DetailView, ListView

from auditoria.services import registrar_auditoria

from .forms import (
    CampusForm,
    CarreraForm,
    CursoForm,
    FacultadForm,
    PlanEstudioForm,
    PlanEstudioCursoForm,
    PlanesDelCursoFormSet,
)
from .models import (
    Campus, 
    Carrera, 
    Curso, 
    Facultad, 
    PlanEstudio, 
    PlanEstudioCurso)

from .services import (
    eliminar_campus,
    eliminar_carrera,
    eliminar_curso,
    eliminar_facultad,
    eliminar_plan_estudio,
)

def es_coordinador_o_admin(user):
    """Return whether a user is authorized to manage academic structure."""
    if not user.is_authenticated:
        return False
    if user.is_superuser:
        return True
    return user.groups.filter(name__in=["Coordinador académico", "Administrador"]).exists()


class CoordinadorRequeridoMixin(LoginRequiredMixin, UserPassesTestMixin):
    """Exige sesión iniciada y rol de coordinador académico o administrador."""

    def test_func(self):
        return es_coordinador_o_admin(self.request.user)


# --- PLANES DE ESTUDIO ---
# Alta, edición y eliminación de planes y cursos se hacen con las vistas
# funcionales de "oferta" (más abajo), que validan rol y registran auditoría.
class PlanEstudioListView(CoordinadorRequeridoMixin, ListView):
    """Display the list of study plans."""
    # Django's generic view mixins require this inheritance depth.
    # pylint: disable=too-many-ancestors
    model = PlanEstudio
    template_name = "academico/plan_list.html"
    context_object_name = "planes"

    def get_queryset(self):
        return (
            PlanEstudio.objects.select_related("carrera")
            .annotate(total_cursos=Count("cursos"))
        )


class PlanEstudioDetailView(CoordinadorRequeridoMixin, DetailView):
    """Show a study plan and allow associating courses with it."""
    # Django's generic view mixins require this inheritance depth.
    # pylint: disable=too-many-ancestors
    model = PlanEstudio
    template_name = "academico/plan_detail.html"
    context_object_name = "plan"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.setdefault("form_asociar", PlanEstudioCursoForm())
        context["detalles"] = self.object.detalle_cursos.select_related("curso")
        return context

    def post(self, request, *args, **kwargs):
        """Associate a course with this study plan."""
        plan = self.get_object()
        form = PlanEstudioCursoForm(request.POST)
        if form.is_valid():
            detalle = form.save(commit=False)
            detalle.plan_estudio = plan
            try:
                with transaction.atomic():
                    detalle.save()
            except IntegrityError:
                messages.error(request, f"El curso '{detalle.curso}' ya pertenece a este plan de estudio.")
            else:
                registrar_auditoria(
                    request.user, "plan_estudio", plan.pk, "MODIFICAR",
                    f"Asociado curso {detalle.curso.codigo} al plan {plan.codigo}")
                messages.success(request, f"Curso '{detalle.curso}' asociado al plan.")
        else:
            messages.error(request, "Verifique los datos ingresados para asociar el curso.")
        return redirect("academico:plan_detail", pk=plan.pk)


@login_required
@user_passes_test(es_coordinador_o_admin)
@require_POST
def desvincular_curso_plan(request, plan_pk, detalle_pk):
    """Desvincular un curso de un plan de estudio."""
    detalle = get_object_or_404(PlanEstudioCurso, pk=detalle_pk, plan_estudio_id=plan_pk)
    codigo_curso = detalle.curso.codigo
    detalle.delete()
    registrar_auditoria(
        request.user, "plan_estudio", plan_pk, "MODIFICAR",
        f"Desvinculado curso {codigo_curso} del plan")
    messages.success(request, "Curso desvinculado del plan de estudio.")
    return redirect("academico:plan_detail", pk=plan_pk)


# --- CURSOS ---
class CursoListView(CoordinadorRequeridoMixin, ListView):
    """Lista los cursos disponibles en el sistema."""

    # pylint: disable=too-many-ancestors
    model = Curso
    template_name = "academico/curso_list.html"
    context_object_name = "cursos"

    def get_queryset(self):
        return Curso.objects.prefetch_related("planes_estudio")


@login_required
@user_passes_test(es_coordinador_o_admin)
def estructura_index(request):
    """Display the academic structure and filter its campus, faculties, and careers."""
    tab = request.GET.get("tab", "facultades")
    if tab not in {"campus", "facultades", "carreras"}:
        tab = "facultades"
    q = request.GET.get("q", "").strip()

    campus_qs = Campus.objects.select_related("institucion").order_by("nombre")
    facultades_qs = (
        Facultad.objects.select_related("institucion")
        .annotate(total_carreras=Count("carreras"))
        .order_by("codigo")
    )
    carreras_qs = (
        Carrera.objects.select_related("facultad")
        .annotate(total_planes=Count("planes_estudio"))
        .order_by("codigo")
    )

    if q:
        campus_qs = campus_qs.filter(Q(nombre__icontains=q) | Q(ciudad__icontains=q))
        facultades_qs = facultades_qs.filter(Q(codigo__icontains=q) | Q(nombre__icontains=q))
        carreras_qs = carreras_qs.filter(Q(codigo__icontains=q) | Q(nombre__icontains=q))

    context = {
        "tab": tab,
        "q": q,
        "campus_list": campus_qs,
        "facultades_list": facultades_qs,
        "carreras_list": carreras_qs,
    }
    return render(request, "academico/estructura/index.html", context)


# --- CRUD CAMPUS ---
@login_required
@user_passes_test(es_coordinador_o_admin)
@transaction.atomic
def campus_crear(request):
    """Crea un nuevo campus a partir del formulario enviado."""
    form = CampusForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        campus = form.save()
        registrar_auditoria(
            request.user, 
            "campus", 
            campus.id, 
            "CREAR", 
            f"Creado campus {campus.nombre}")
        messages.success(request, f"Campus '{campus.nombre}' registrado exitosamente.")
        return redirect("/academico/estructura/?tab=campus")
    return render(request, 
                  "academico/estructura/campus_form.html", 
                  {"form": form, "accion": "Registrar"})


@login_required
@user_passes_test(es_coordinador_o_admin)
@transaction.atomic
def campus_editar(request, pk):
    """Edita los datos de un campus existente."""
    campus = get_object_or_404(Campus, pk=pk)
    form = CampusForm(request.POST if request.method == "POST" else None, instance=campus)
    if request.method == "POST" and form.is_valid():
        campus = form.save()
        registrar_auditoria(
            request.user, 
            "campus", 
            campus.id, 
            "MODIFICAR", 
            f"Actualizado campus {campus.nombre}")
        messages.success(request, f"Campus '{campus.nombre}' actualizado exitosamente.")
        return redirect("/academico/estructura/?tab=campus")
    return render(
        request, 
        "academico/estructura/campus_form.html", 
        {"form": form, "accion": "Editar", "objeto": campus})


@login_required
@user_passes_test(es_coordinador_o_admin)
@require_POST
@transaction.atomic
def campus_eliminar(request, pk):
    """Elimina un campus existente y confirma el resultado al usuario."""
    campus = get_object_or_404(Campus.objects.select_for_update(), pk=pk)
    ok, mensaje = eliminar_campus(campus, request.user)
    (messages.success if ok else messages.error)(request, mensaje)
    return redirect("/academico/estructura/?tab=campus")


# --- CRUD FACULTAD ---
@login_required
@user_passes_test(es_coordinador_o_admin)
@transaction.atomic
def facultad_crear(request):
    """Registra una nueva facultad y confirma el resultado al usuario."""
    form = FacultadForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        facultad = form.save()
        registrar_auditoria(
            request.user, 
            "facultad", 
            facultad.id, 
            "CREAR", 
            f"Creada facultad {facultad.codigo}")
        messages.success(request, f"Facultad '{facultad.nombre}' registrada exitosamente.")
        return redirect("/academico/estructura/?tab=facultades")
    return render(request, 
                  "academico/estructura/facultad_form.html", 
                  {"form": form, "accion": "Registrar"})


@login_required
@user_passes_test(es_coordinador_o_admin)
@transaction.atomic
def facultad_editar(request, pk):
    """Actualiza una facultad existente y confirma el resultado al usuario."""
    facultad = get_object_or_404(Facultad, pk=pk)
    form = FacultadForm(request.POST if request.method == "POST" else None, instance=facultad)
    if request.method == "POST" and form.is_valid():
        facultad = form.save()
        registrar_auditoria(
            request.user, 
            "facultad", 
            facultad.id, 
            "MODIFICAR", 
            f"Actualizada facultad {facultad.codigo}")
        messages.success(
            request, 
            f"Facultad '{facultad.nombre}' actualizada exitosamente.")
        return redirect("/academico/estructura/?tab=facultades")
    return render(request, 
                  "academico/estructura/facultad_form.html", 
                  {"form": form, "accion": "Editar", "objeto": facultad})


@login_required
@user_passes_test(es_coordinador_o_admin)
@require_POST
@transaction.atomic
def facultad_eliminar(request, pk):
    """Elimina una facultad y confirma el resultado al usuario."""
    facultad = get_object_or_404(Facultad.objects.select_for_update(), pk=pk)
    ok, mensaje = eliminar_facultad(facultad, request.user)
    (messages.success if ok else messages.error)(request, mensaje)
    return redirect("/academico/estructura/?tab=facultades")


# --- CRUD CARRERA ---
@login_required
@user_passes_test(es_coordinador_o_admin)
@transaction.atomic
def carrera_crear(request):
    """Crea una carrera y registra el resultado al usuario."""
    form = CarreraForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        carrera = form.save()
        registrar_auditoria(
            request.user, 
            "carrera", 
            carrera.id, 
            "CREAR", 
            f"Creada carrera {carrera.codigo}")
        messages.success(request, f"Carrera '{carrera.nombre}' registrada exitosamente.")
        return redirect("/academico/estructura/?tab=carreras")
    return render(request, 
                  "academico/estructura/carrera_form.html", 
                  {"form": form, "accion": "Registrar"})


@login_required
@user_passes_test(es_coordinador_o_admin)
@transaction.atomic
def carrera_editar(request, pk):
    """Edita una carrera y registra el resultado al usuario."""
    carrera = get_object_or_404(Carrera, pk=pk)
    form = CarreraForm(request.POST if request.method == "POST" else None, instance=carrera)
    if request.method == "POST" and form.is_valid():
        carrera = form.save()
        registrar_auditoria(
            request.user, 
            "carrera", 
            carrera.id, 
            "MODIFICAR", 
            f"Actualizada carrera {carrera.codigo}")
        messages.success(request, f"Carrera '{carrera.nombre}' actualizada exitosamente.")
        return redirect("/academico/estructura/?tab=carreras")
    return render(
        request, 
        "academico/estructura/carrera_form.html", 
        {"form": form, "accion": "Editar", "objeto": carrera})


@login_required
@user_passes_test(es_coordinador_o_admin)
@require_POST
@transaction.atomic
def carrera_eliminar(request, pk):
    """Elimina una carrera y registra el resultado al usuario."""
    carrera = get_object_or_404(Carrera.objects.select_for_update(), pk=pk)
    ok, mensaje = eliminar_carrera(carrera, request.user)
    (messages.success if ok else messages.error)(request, mensaje)
    return redirect("/academico/estructura/?tab=carreras")


@login_required
@user_passes_test(es_coordinador_o_admin)
def oferta_index(request):
    """Indice de Ofertas."""
    tab = request.GET.get("tab", "planes")
    if tab not in {"planes", "cursos"}:
        tab = "planes"
    q = request.GET.get("q", "").strip()
    carrera_id = request.GET.get("carrera", "").strip()
    plan_id = request.GET.get("plan", "").strip()

    planes_qs = (
        PlanEstudio.objects.select_related("carrera", "carrera__facultad")
        .annotate(total_cursos=Count("cursos"))
        .order_by("carrera__codigo", "-anio_vigencia", "codigo")
    )
    vinculos = PlanEstudioCurso.objects.select_related(
        "plan_estudio",
        "plan_estudio__carrera").order_by("plan_estudio__codigo")
    cursos_qs = Curso.objects.prefetch_related(Prefetch("asignaciones_plan", queryset=vinculos))
    planes_filtro = PlanEstudio.objects.select_related("carrera").order_by("codigo")
    filtros_cursos = {}

    if carrera_id.isdecimal():
        planes_qs = planes_qs.filter(carrera_id=carrera_id)
        planes_filtro = planes_filtro.filter(carrera_id=carrera_id)
        filtros_cursos["planes_estudio__carrera_id"] = carrera_id

    if plan_id.isdecimal():
        filtros_cursos["planes_estudio__pk"] = plan_id

    if q:
        planes_qs = planes_qs.filter(
            Q(codigo__icontains=q) | Q(nombre__icontains=q) | Q(carrera__nombre__icontains=q))
        cursos_qs = cursos_qs.filter(
            Q(codigo__icontains=q) | Q(nombre__icontains=q) | Q(planes_estudio__codigo__icontains=q))

    cursos_qs = cursos_qs.filter(**filtros_cursos).distinct()

    context = {
        "tab": tab,
        "q": q,
        "carrera_id": carrera_id,
        "plan_id": plan_id,
        "carreras": Carrera.objects.order_by("nombre"),
        "planes_filtro": planes_filtro,
        "planes_list": planes_qs,
        "cursos_list": cursos_qs,
    }
    return render(request, "academico/oferta/index.html", context)


# --- CRUD PLAN DE ESTUDIO ---
@login_required
@user_passes_test(es_coordinador_o_admin)
@transaction.atomic
def plan_crear(request):
    """Registra un nuevo plan de estudio."""
    form = PlanEstudioForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        plan = form.save()
        registrar_auditoria(
            request.user, 
            "plan_estudio", 
            plan.id, 
            "CREAR", 
            f"Creado plan {plan.codigo}")
        messages.success(request, f"Plan de estudio '{plan.codigo}' registrado exitosamente.")
        return redirect("/academico/oferta/?tab=planes")
    return render(request, "academico/oferta/plan_form.html", {"form": form, "accion": "Registrar"})


@login_required
@user_passes_test(es_coordinador_o_admin)
@transaction.atomic
def plan_editar(request, pk):
    """Edita un plan de estudio existente."""
    plan = get_object_or_404(PlanEstudio, pk=pk)
    form = PlanEstudioForm(request.POST if request.method == "POST" else None, instance=plan)
    if request.method == "POST" and form.is_valid():
        plan = form.save()
        registrar_auditoria(
            request.user, 
            "plan_estudio", 
            plan.id, 
            "MODIFICAR", 
            f"Actualizado plan {plan.codigo}")
        messages.success(request, f"Plan de estudio '{plan.codigo}' actualizado exitosamente.")
        return redirect("/academico/oferta/?tab=planes")
    return render(
        request, 
        "academico/oferta/plan_form.html", 
        {"form": form, "accion": "Editar", "objeto": plan})


@login_required
@user_passes_test(es_coordinador_o_admin)
@require_POST
@transaction.atomic
def plan_eliminar(request, pk):
    """Elimina un plan de estudio y muestra el resultado de la operación."""
    plan = get_object_or_404(PlanEstudio.objects.select_for_update(), pk=pk)
    ok, mensaje = eliminar_plan_estudio(plan, request.user)
    (messages.success if ok else messages.error)(request, mensaje)
    return redirect("/academico/oferta/?tab=planes")


# --- CRUD CURSO ---
@login_required
@user_passes_test(es_coordinador_o_admin)
@transaction.atomic
def curso_crear(request):
    """Crear curso  y muestra el resultado de la operación."""
    return _curso_formulario(request)


@login_required
@user_passes_test(es_coordinador_o_admin)
@transaction.atomic
def curso_editar(request, pk):
    """Editar un curso y muestra el resultado de la operación."""
    cursos = Curso.objects.select_for_update() if request.method == "POST" else Curso.objects.all()
    return _curso_formulario(request, get_object_or_404(cursos, pk=pk))


def _curso_formulario(request, curso=None):
    """Formulario de curso."""
    datos = request.POST if request.method == "POST" else None
    plan_id = request.GET.get("plan", "")
    inicial = [{"plan_estudio": plan_id}] if curso is None and plan_id.isdecimal() else []
    form = CursoForm(datos, instance=curso)
    vinculos = PlanesDelCursoFormSet(
        datos, 
        instance=form.instance, 
        initial=inicial, 
        prefix="planes")
    accion = "Registrar" if curso is None else "Editar"

    if datos is not None:
        curso_valido = form.is_valid()
        vinculos_validos = vinculos.is_valid()
        if curso_valido and vinculos_validos:
            curso_guardado = form.save()
            vinculos.instance = curso_guardado
            vinculos.save()
            registrar_auditoria(
                request.user,
                "curso",
                curso_guardado.pk,
                "CREAR" if curso is None else "MODIFICAR",
                f"{accion} curso {curso_guardado.codigo}",
            )
            messages.success(
                request, 
                f"Curso '{curso_guardado.codigo} - {curso_guardado.nombre}' guardado correctamente.")
            return redirect(f"{reverse('academico:oferta_index')}?tab=cursos")

    return render(
        request,
        "academico/oferta/curso_form.html",
        {"form": form, "vinculos": vinculos, "accion": accion, "objeto": curso},
    )


@login_required
@user_passes_test(es_coordinador_o_admin)
@require_POST
@transaction.atomic
def curso_eliminar(request, pk):
    """Eliminar un curso y muestra el resultado de la operación."""
    curso = get_object_or_404(Curso.objects.select_for_update(), pk=pk)
    ok, mensaje = eliminar_curso(curso, request.user)
    (messages.success if ok else messages.error)(request, mensaje)
    return redirect(f"{reverse('academico:oferta_index')}?tab=cursos")
