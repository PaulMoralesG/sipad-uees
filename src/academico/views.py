"""SIPAD: views.py - Vistas de la aplicación academico."""
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db import transaction, IntegrityError
from django.db.models import ProtectedError, Count, Prefetch, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse, reverse_lazy
from django.views.decorators.http import require_POST
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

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

# --- PLANES DE ESTUDIO ---
class PlanEstudioListView(LoginRequiredMixin, ListView):
    """Display the list of study plans."""
    # Django's generic view mixins require this inheritance depth.
    # pylint: disable=too-many-ancestors
    model = PlanEstudio
    template_name = "academico/plan_list.html"
    context_object_name = "planes"


class PlanEstudioCreateView(LoginRequiredMixin, CreateView):
    """Create a study plan."""
    # Django's generic view mixins require this inheritance depth.
    # pylint: disable=too-many-ancestors
    model = PlanEstudio
    form_class = PlanEstudioForm
    template_name = "academico/estructura_form.html"
    success_url = reverse_lazy("academico:plan_list")

    def form_valid(self, form):
        messages.success(self.request, "Plan de estudio registrado correctamente.")
        return super().form_valid(form)


class PlanEstudioUpdateView(LoginRequiredMixin, UpdateView):
    """Update a study plan."""
    # Django's generic view mixins require this inheritance depth.
    # pylint: disable=too-many-ancestors
    model = PlanEstudio
    form_class = PlanEstudioForm
    template_name = "academico/estructura_form.html"
    success_url = reverse_lazy("academico:plan_list")

    def form_valid(self, form):
        messages.success(self.request, "Plan de estudio actualizado correctamente.")
        return super().form_valid(form)


class PlanEstudioDetailView(LoginRequiredMixin, DetailView):
    """Show a study plan and allow associating courses with it."""
    # Django's generic view mixins require this inheritance depth.
    # pylint: disable=too-many-ancestors
    model = PlanEstudio
    template_name = "academico/plan_detail.html"
    context_object_name = "plan"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["form_asociar"] = PlanEstudioCursoForm()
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
                detalle.save()
                messages.success(request, f"Curso '{detalle.curso}' asociado al plan.")
            except IntegrityError:
                messages.error(request, f"El curso '{detalle.curso}' ya pertenece a este plan de estudio.")
        else:
            messages.error(request, "Verifique los datos ingresados para asociar el curso.")
        return redirect("academico:plan_detail", pk=plan.pk)


def desvincular_curso_plan(request, plan_pk, detalle_pk):
    """Desvincular un curso de un plan de estudio."""
    if request.method == "POST":
        detalle = get_object_or_404(PlanEstudioCurso, pk=detalle_pk, plan_estudio_id=plan_pk)
        detalle.delete()
        messages.success(request, "Curso desvinculado del plan de estudio.")
    return redirect("academico:plan_detail", pk=plan_pk)


# --- CURSOS ---
class CursoListView(LoginRequiredMixin, ListView):
    """Lista los cursos disponibles en el sistema."""

    # pylint: disable=too-many-ancestors
    model = Curso
    template_name = "academico/curso_list.html"
    context_object_name = "cursos"


class CursoCreateView(LoginRequiredMixin, CreateView):
    """Registra un curso nuevo."""
    # pylint: disable=too-many-ancestors
    model = Curso
    form_class = CursoForm
    template_name = "academico/estructura_form.html"
    success_url = reverse_lazy("academico:curso_list")

    def form_valid(self, form):
        messages.success(self.request, "Curso registrado correctamente.")
        return super().form_valid(form)


class CursoUpdateView(LoginRequiredMixin, UpdateView):
    """Actualiza los datos de un curso existente."""

    # pylint: disable=too-many-ancestors
    model = Curso
    form_class = CursoForm
    template_name = "academico/estructura_form.html"
    success_url = reverse_lazy("academico:curso_list")

    def form_valid(self, form):
        messages.success(self.request, "Curso actualizado correctamente.")
        return super().form_valid(form)


class CursoDeleteView(LoginRequiredMixin, DeleteView):
    """Elimina un curso y muestra un mensaje según el resultado."""
    # pylint: disable=too-many-ancestors
    model = Curso
    template_name = "academico/estructura_confirm_delete.html"
    success_url = reverse_lazy("academico:curso_list")

    def post(self, request, *args, **kwargs):
        obj = self.get_object()
        try:
            obj.delete()
            messages.success(request, "Curso eliminado correctamente.")
        except ProtectedError:
            messages.error(
                request,
                f"No se puede eliminar el curso '{obj}' porque está asociado a uno o más planes de estudio.",
            )
        return redirect(self.success_url)

def es_coordinador_o_admin(user):
    """Return whether a user is authorized to manage academic structure."""
    if not user.is_authenticated:
        return False
    if user.is_superuser:
        return True
    return user.groups.filter(name__in=["Coordinador académico", "Administrador"]).exists()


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
            Q(codigo__icontains=q) | Q(carrera__nombre__icontains=q))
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
