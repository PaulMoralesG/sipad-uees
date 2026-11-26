from django.contrib import messages
from django.contrib.auth.mixins import UserPassesTestMixin
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db import transaction
from django.db.models import Count, Prefetch, Q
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


class AccesoEstructuraMixin(UserPassesTestMixin):
    def test_func(self):
        return es_coordinador_o_admin(self.request.user)


class EdicionEstructuraMixin(AccesoEstructuraMixin):
    template_name = "academico/estructura_form.html"
    mensaje_exito = ""

    def get_context_data(self, **kwargs):
        contexto = super().get_context_data(**kwargs)
        contexto["nombre_entidad"] = self.model._meta.verbose_name
        return contexto

    @transaction.atomic
    def form_valid(self, form):
        accion = "CREAR" if self.object is None else "MODIFICAR"
        respuesta = super().form_valid(form)
        registrar_auditoria(
            self.request.user,
            self.model._meta.model_name,
            self.object.pk,
            accion,
            self.mensaje_exito,
        )
        messages.success(self.request, self.mensaje_exito)
        return respuesta


class EliminacionEstructuraView(AccesoEstructuraMixin, DeleteView):
    http_method_names = ["get", "post", "head", "options"]
    template_name = "academico/estructura_confirm_delete.html"

    @transaction.atomic
    def post(self, request, *args, **kwargs):
        self.object = self.get_object(queryset=self.get_queryset().select_for_update())
        ok, mensaje = self.servicio_eliminar(self.object, request.user)
        (messages.success if ok else messages.error)(request, mensaje)
        return redirect(self.success_url)


# --- FACULTADES ---
class FacultadListView(AccesoEstructuraMixin, ListView):
    model = Facultad
    template_name = "academico/facultad_list.html"
    context_object_name = "facultades"


class FacultadCreateView(EdicionEstructuraMixin, CreateView):
    model = Facultad
    form_class = FacultadForm
    success_url = reverse_lazy("academico:facultad_list")
    mensaje_exito = "Facultad registrada correctamente."


class FacultadUpdateView(EdicionEstructuraMixin, UpdateView):
    model = Facultad
    form_class = FacultadForm
    success_url = reverse_lazy("academico:facultad_list")
    mensaje_exito = "Facultad actualizada correctamente."


class FacultadDeleteView(EliminacionEstructuraView):
    model = Facultad
    success_url = reverse_lazy("academico:facultad_list")
    servicio_eliminar = staticmethod(eliminar_facultad)


# --- CARRERAS ---
class CarreraListView(AccesoEstructuraMixin, ListView):
    model = Carrera
    template_name = "academico/carrera_list.html"
    context_object_name = "carreras"


class CarreraCreateView(EdicionEstructuraMixin, CreateView):
    model = Carrera
    form_class = CarreraForm
    success_url = reverse_lazy("academico:carrera_list")
    mensaje_exito = "Carrera registrada correctamente."


class CarreraUpdateView(EdicionEstructuraMixin, UpdateView):
    model = Carrera
    form_class = CarreraForm
    success_url = reverse_lazy("academico:carrera_list")
    mensaje_exito = "Carrera actualizada correctamente."


class CarreraDeleteView(EliminacionEstructuraView):
    model = Carrera
    success_url = reverse_lazy("academico:carrera_list")
    servicio_eliminar = staticmethod(eliminar_carrera)


# --- CAMPUS ---
class CampusListView(AccesoEstructuraMixin, ListView):
    model = Campus
    template_name = "academico/campus_list.html"
    context_object_name = "campus_list"


class CampusCreateView(EdicionEstructuraMixin, CreateView):
    model = Campus
    form_class = CampusForm
    success_url = reverse_lazy("academico:campus_list")
    mensaje_exito = "Campus registrado correctamente."


class CampusUpdateView(EdicionEstructuraMixin, UpdateView):
    model = Campus
    form_class = CampusForm
    success_url = reverse_lazy("academico:campus_list")
    mensaje_exito = "Campus actualizado correctamente."


class CampusDeleteView(EliminacionEstructuraView):
    model = Campus
    success_url = reverse_lazy("academico:campus_list")
    servicio_eliminar = staticmethod(eliminar_campus)

    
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
