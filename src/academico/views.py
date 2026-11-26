from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db import transaction
from django.db.models import ProtectedError, Count, Prefetch, Q
from django.shortcuts import get_object_or_404, redirect, render, reverse_lazy
from django.urls import reverse
from django.views.decorators.http import require_POST, CreateView, DeleteView, ListView, UpdateView

from auditoria.services import registrar_auditoria

from .forms import (
    CampusForm,
    CarreraForm,
    CursoForm,
    FacultadForm,
    PlanEstudioForm,
    PlanesDelCursoFormSet,
)
from .models import Campus, Carrera, Curso, Facultad, PlanEstudio, PlanEstudioCurso
from .services import (
    eliminar_campus,
    eliminar_carrera,
    eliminar_curso,
    eliminar_facultad,
    eliminar_plan_estudio,
)

# --- FACULTADES ---
class FacultadListView(LoginRequiredMixin, ListView):
    model = Facultad
    template_name = "academico/facultad_list.html"
    context_object_name = "facultades"


class FacultadCreateView(LoginRequiredMixin, CreateView):
    model = Facultad
    form_class = FacultadForm
    template_name = "academico/estructura_form.html"
    success_url = reverse_lazy("academico:facultad_list")

    def form_valid(self, form):
        messages.success(self.request, "Facultad registrada correctamente.")
        return super().form_valid(form)


class FacultadUpdateView(LoginRequiredMixin, UpdateView):
    model = Facultad
    form_class = FacultadForm
    template_name = "academico/estructura_form.html"
    success_url = reverse_lazy("academico:facultad_list")

    def form_valid(self, form):
        messages.success(self.request, "Facultad actualizada correctamente.")
        return super().form_valid(form)


class FacultadDeleteView(LoginRequiredMixin, DeleteView):
    model = Facultad
    template_name = "academico/estructura_confirm_delete.html"
    success_url = reverse_lazy("academico:facultad_list")

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        try:
            self.object.delete()
            messages.success(request, "Facultad eliminada correctamente.")
        except ProtectedError:
            messages.error(
                request,
                f"No se puede eliminar la facultad '{self.object}' porque tiene carreras asociadas.",
            )
        return redirect(self.success_url)


# --- CARRERAS ---
class CarreraListView(LoginRequiredMixin, ListView):
    model = Carrera
    template_name = "academico/carrera_list.html"
    context_object_name = "carreras"


class CarreraCreateView(LoginRequiredMixin, CreateView):
    model = Carrera
    form_class = CarreraForm
    template_name = "academico/estructura_form.html"
    success_url = reverse_lazy("academico:carrera_list")

    def form_valid(self, form):
        messages.success(self.request, "Carrera registrada correctamente.")
        return super().form_valid(form)


class CarreraUpdateView(LoginRequiredMixin, UpdateView):
    model = Carrera
    form_class = CarreraForm
    template_name = "academico/estructura_form.html"
    success_url = reverse_lazy("academico:carrera_list")

    def form_valid(self, form):
        messages.success(self.request, "Carrera actualizada correctamente.")
        return super().form_valid(form)


class CarreraDeleteView(LoginRequiredMixin, DeleteView):
    model = Carrera
    template_name = "academico/estructura_confirm_delete.html"
    success_url = reverse_lazy("academico:carrera_list")

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        try:
            self.object.delete()
            messages.success(request, "Carrera eliminada correctamente.")
        except ProtectedError:
            messages.error(
                request,
                f"No se puede eliminar la carrera '{self.object}' porque tiene planes de estudio asociados.",
            )
        return redirect(self.success_url)


# --- CAMPUS ---
class CampusListView(LoginRequiredMixin, ListView):
    model = Campus
    template_name = "academico/campus_list.html"
    context_object_name = "campus_list"


class CampusCreateView(LoginRequiredMixin, CreateView):
    model = Campus
    form_class = CampusForm
    template_name = "academico/estructura_form.html"
    success_url = reverse_lazy("academico:campus_list")

    def form_valid(self, form):
        messages.success(self.request, "Campus registrado correctamente.")
        return super().form_valid(form)


class CampusUpdateView(LoginRequiredMixin, UpdateView):
    model = Campus
    form_class = CampusForm
    template_name = "academico/estructura_form.html"
    success_url = reverse_lazy("academico:campus_list")

    def form_valid(self, form):
        messages.success(self.request, "Campus actualizado correctamente.")
        return super().form_valid(form)


class CampusDeleteView(LoginRequiredMixin, DeleteView):
    model = Campus
    template_name = "academico/estructura_confirm_delete.html"
    success_url = reverse_lazy("academico:campus_list")

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        try:
            self.object.delete()
            messages.success(request, "Campus eliminado correctamente.")
        except ProtectedError:
            messages.error(
                request,
                f"No se puede eliminar el campus '{self.object}' porque tiene recursos o dependencias asociadas.",
            )
        return redirect(self.success_url)
    
def es_coordinador_o_admin(user):
    if not user.is_authenticated:
        return False
    if user.is_superuser:
        return True
    return user.groups.filter(name__in=["Coordinador académico", "Administrador"]).exists()


@login_required
@user_passes_test(es_coordinador_o_admin)
def estructura_index(request):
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
        .annotate(total_planes=Count("planes"))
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
    form = CampusForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        campus = form.save()
        registrar_auditoria(request.user, "campus", campus.id, "CREAR", f"Creado campus {campus.nombre}")
        messages.success(request, f"Campus '{campus.nombre}' registrado exitosamente.")
        return redirect("/academico/estructura/?tab=campus")
    return render(request, "academico/estructura/campus_form.html", {"form": form, "accion": "Registrar"})


@login_required
@user_passes_test(es_coordinador_o_admin)
@transaction.atomic
def campus_editar(request, pk):
    campus = get_object_or_404(Campus, pk=pk)
    form = CampusForm(request.POST if request.method == "POST" else None, instance=campus)
    if request.method == "POST" and form.is_valid():
        campus = form.save()
        registrar_auditoria(request.user, "campus", campus.id, "MODIFICAR", f"Actualizado campus {campus.nombre}")
        messages.success(request, f"Campus '{campus.nombre}' actualizado exitosamente.")
        return redirect("/academico/estructura/?tab=campus")
    return render(request, "academico/estructura/campus_form.html", {"form": form, "accion": "Editar", "objeto": campus})


@login_required
@user_passes_test(es_coordinador_o_admin)
@require_POST
@transaction.atomic
def campus_eliminar(request, pk):
    campus = get_object_or_404(Campus.objects.select_for_update(), pk=pk)
    ok, mensaje = eliminar_campus(campus, request.user)
    (messages.success if ok else messages.error)(request, mensaje)
    return redirect("/academico/estructura/?tab=campus")


# --- CRUD FACULTAD ---
@login_required
@user_passes_test(es_coordinador_o_admin)
@transaction.atomic
def facultad_crear(request):
    form = FacultadForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        facultad = form.save()
        registrar_auditoria(request.user, "facultad", facultad.id, "CREAR", f"Creada facultad {facultad.codigo}")
        messages.success(request, f"Facultad '{facultad.nombre}' registrada exitosamente.")
        return redirect("/academico/estructura/?tab=facultades")
    return render(request, "academico/estructura/facultad_form.html", {"form": form, "accion": "Registrar"})


@login_required
@user_passes_test(es_coordinador_o_admin)
@transaction.atomic
def facultad_editar(request, pk):
    facultad = get_object_or_404(Facultad, pk=pk)
    form = FacultadForm(request.POST if request.method == "POST" else None, instance=facultad)
    if request.method == "POST" and form.is_valid():
        facultad = form.save()
        registrar_auditoria(request.user, "facultad", facultad.id, "MODIFICAR", f"Actualizada facultad {facultad.codigo}")
        messages.success(request, f"Facultad '{facultad.nombre}' actualizada exitosamente.")
        return redirect("/academico/estructura/?tab=facultades")
    return render(request, "academico/estructura/facultad_form.html", {"form": form, "accion": "Editar", "objeto": facultad})


@login_required
@user_passes_test(es_coordinador_o_admin)
@require_POST
@transaction.atomic
def facultad_eliminar(request, pk):
    facultad = get_object_or_404(Facultad.objects.select_for_update(), pk=pk)
    ok, mensaje = eliminar_facultad(facultad, request.user)
    (messages.success if ok else messages.error)(request, mensaje)
    return redirect("/academico/estructura/?tab=facultades")


# --- CRUD CARRERA ---
@login_required
@user_passes_test(es_coordinador_o_admin)
@transaction.atomic
def carrera_crear(request):
    form = CarreraForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        carrera = form.save()
        registrar_auditoria(request.user, "carrera", carrera.id, "CREAR", f"Creada carrera {carrera.codigo}")
        messages.success(request, f"Carrera '{carrera.nombre}' registrada exitosamente.")
        return redirect("/academico/estructura/?tab=carreras")
    return render(request, "academico/estructura/carrera_form.html", {"form": form, "accion": "Registrar"})


@login_required
@user_passes_test(es_coordinador_o_admin)
@transaction.atomic
def carrera_editar(request, pk):
    carrera = get_object_or_404(Carrera, pk=pk)
    form = CarreraForm(request.POST if request.method == "POST" else None, instance=carrera)
    if request.method == "POST" and form.is_valid():
        carrera = form.save()
        registrar_auditoria(request.user, "carrera", carrera.id, "MODIFICAR", f"Actualizada carrera {carrera.codigo}")
        messages.success(request, f"Carrera '{carrera.nombre}' actualizada exitosamente.")
        return redirect("/academico/estructura/?tab=carreras")
    return render(request, "academico/estructura/carrera_form.html", {"form": form, "accion": "Editar", "objeto": carrera})


@login_required
@user_passes_test(es_coordinador_o_admin)
@require_POST
@transaction.atomic
def carrera_eliminar(request, pk):
    carrera = get_object_or_404(Carrera.objects.select_for_update(), pk=pk)
    ok, mensaje = eliminar_carrera(carrera, request.user)
    (messages.success if ok else messages.error)(request, mensaje)
    return redirect("/academico/estructura/?tab=carreras")


@login_required
@user_passes_test(es_coordinador_o_admin)
def oferta_index(request):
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
    vinculos = PlanEstudioCurso.objects.select_related("plan", "plan__carrera").order_by("plan__codigo")
    cursos_qs = Curso.objects.prefetch_related(Prefetch("planestudiocurso_set", queryset=vinculos))
    planes_filtro = PlanEstudio.objects.select_related("carrera").order_by("codigo")
    filtros_cursos = {}

    if carrera_id.isdecimal():
        planes_qs = planes_qs.filter(carrera_id=carrera_id)
        planes_filtro = planes_filtro.filter(carrera_id=carrera_id)
        filtros_cursos["planes__carrera_id"] = carrera_id

    if plan_id.isdecimal():
        filtros_cursos["planes__pk"] = plan_id

    if q:
        planes_qs = planes_qs.filter(Q(codigo__icontains=q) | Q(carrera__nombre__icontains=q))
        cursos_qs = cursos_qs.filter(Q(codigo__icontains=q) | Q(nombre__icontains=q) | Q(planes__codigo__icontains=q))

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
    form = PlanEstudioForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        plan = form.save()
        registrar_auditoria(request.user, "plan_estudio", plan.id, "CREAR", f"Creado plan {plan.codigo}")
        messages.success(request, f"Plan de estudio '{plan.codigo}' registrado exitosamente.")
        return redirect("/academico/oferta/?tab=planes")
    return render(request, "academico/oferta/plan_form.html", {"form": form, "accion": "Registrar"})


@login_required
@user_passes_test(es_coordinador_o_admin)
@transaction.atomic
def plan_editar(request, pk):
    plan = get_object_or_404(PlanEstudio, pk=pk)
    form = PlanEstudioForm(request.POST if request.method == "POST" else None, instance=plan)
    if request.method == "POST" and form.is_valid():
        plan = form.save()
        registrar_auditoria(request.user, "plan_estudio", plan.id, "MODIFICAR", f"Actualizado plan {plan.codigo}")
        messages.success(request, f"Plan de estudio '{plan.codigo}' actualizado exitosamente.")
        return redirect("/academico/oferta/?tab=planes")
    return render(request, "academico/oferta/plan_form.html", {"form": form, "accion": "Editar", "objeto": plan})


@login_required
@user_passes_test(es_coordinador_o_admin)
@require_POST
@transaction.atomic
def plan_eliminar(request, pk):
    plan = get_object_or_404(PlanEstudio.objects.select_for_update(), pk=pk)
    ok, mensaje = eliminar_plan_estudio(plan, request.user)
    (messages.success if ok else messages.error)(request, mensaje)
    return redirect("/academico/oferta/?tab=planes")


# --- CRUD CURSO ---
@login_required
@user_passes_test(es_coordinador_o_admin)
@transaction.atomic
def curso_crear(request):
    return _curso_formulario(request)


@login_required
@user_passes_test(es_coordinador_o_admin)
@transaction.atomic
def curso_editar(request, pk):
    cursos = Curso.objects.select_for_update() if request.method == "POST" else Curso.objects.all()
    return _curso_formulario(request, get_object_or_404(cursos, pk=pk))


def _curso_formulario(request, curso=None):
    datos = request.POST if request.method == "POST" else None
    plan_id = request.GET.get("plan", "")
    inicial = [{"plan": plan_id}] if curso is None and plan_id.isdecimal() else []
    form = CursoForm(datos, instance=curso)
    vinculos = PlanesDelCursoFormSet(datos, instance=form.instance, initial=inicial, prefix="planes")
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
            messages.success(request, f"Curso '{curso_guardado.codigo} - {curso_guardado.nombre}' guardado correctamente.")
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
    curso = get_object_or_404(Curso.objects.select_for_update(), pk=pk)
    ok, mensaje = eliminar_curso(curso, request.user)
    (messages.success if ok else messages.error)(request, mensaje)
    return redirect(f"{reverse('academico:oferta_index')}?tab=cursos")
