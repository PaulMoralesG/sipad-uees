from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import CampusForm, CarreraForm, FacultadForm
from .models import Campus, Carrera, Facultad
from .services import (
    eliminar_campus,
    eliminar_carrera,
    eliminar_curso,
    eliminar_facultad,
    eliminar_plan_estudio,
    registrar_auditoria,
)


def es_coordinador_o_admin(user):
    if not user.is_authenticated:
        return False
    if user.is_superuser:
        return True
    return user.groups.filter(name__in=["Coordinador", "Administrador"]).exists()


@login_required
@user_passes_test(es_coordinador_o_admin)
def estructura_index(request):
    tab = request.GET.get("tab", "facultades")
    q = request.GET.get("q", "").strip()

    campus_qs = Campus.objects.annotate(total_facultades=Count("facultades")).order_by("codigo")
    facultades_qs = (
        Facultad.objects.select_related("campus")
        .annotate(total_carreras=Count("carreras"))
        .order_by("codigo")
    )
    carreras_qs = (
        Carrera.objects.select_related("facultad", "facultad__campus")
        .annotate(total_planes=Count("planes_estudio"))
        .order_by("codigo")
    )

    if q:
        campus_qs = campus_qs.filter(Q(codigo__icontains=q) | Q(nombre__icontains=q) | Q(ciudad__icontains=q))
        facultades_qs = facultades_qs.filter(Q(codigo__icontains=q) | Q(nombre__icontains=q) | Q(decano__icontains=q))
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
def campus_crear(request):
    form = CampusForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        campus = form.save()
        registrar_auditoria(request.user, "campus", campus.id, "INSERT", f"Creado campus {campus.codigo}")
        messages.success(request, f"Campus '{campus.nombre}' registrado exitosamente.")
        return redirect("/academico/estructura/?tab=campus")
    return render(request, "academico/estructura/campus_form.html", {"form": form, "accion": "Registrar"})


@login_required
@user_passes_test(es_coordinador_o_admin)
def campus_editar(request, pk):
    campus = get_object_or_404(Campus, pk=pk)
    form = CampusForm(request.POST or None, instance=campus)
    if request.method == "POST" and form.is_valid():
        campus = form.save()
        registrar_auditoria(request.user, "campus", campus.id, "UPDATE", f"Actualizado campus {campus.codigo}")
        messages.success(request, f"Campus '{campus.nombre}' actualizado exitosamente.")
        return redirect("/academico/estructura/?tab=campus")
    return render(request, "academico/estructura/campus_form.html", {"form": form, "accion": "Editar", "objeto": campus})


@login_required
@user_passes_test(es_coordinador_o_admin)
def campus_eliminar(request, pk):
    if request.method == "POST":
        campus = get_object_or_404(Campus, pk=pk)
        ok, mensaje = eliminar_campus(campus, request.user)
        (messages.success if ok else messages.error)(request, mensaje)
    return redirect("/academico/estructura/?tab=campus")


# --- CRUD FACULTAD ---
@login_required
@user_passes_test(es_coordinador_o_admin)
def facultad_crear(request):
    form = FacultadForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        facultad = form.save()
        registrar_auditoria(request.user, "facultad", facultad.id, "INSERT", f"Creada facultad {facultad.codigo}")
        messages.success(request, f"Facultad '{facultad.nombre}' registrada exitosamente.")
        return redirect("/academico/estructura/?tab=facultades")
    return render(request, "academico/estructura/facultad_form.html", {"form": form, "accion": "Registrar"})


@login_required
@user_passes_test(es_coordinador_o_admin)
def facultad_editar(request, pk):
    facultad = get_object_or_404(Facultad, pk=pk)
    form = FacultadForm(request.POST or None, instance=facultad)
    if request.method == "POST" and form.is_valid():
        facultad = form.save()
        registrar_auditoria(request.user, "facultad", facultad.id, "UPDATE", f"Actualizada facultad {facultad.codigo}")
        messages.success(request, f"Facultad '{facultad.nombre}' actualizada exitosamente.")
        return redirect("/academico/estructura/?tab=facultades")
    return render(request, "academico/estructura/facultad_form.html", {"form": form, "accion": "Editar", "objeto": facultad})


@login_required
@user_passes_test(es_coordinador_o_admin)
def facultad_eliminar(request, pk):
    if request.method == "POST":
        facultad = get_object_or_404(Facultad, pk=pk)
        ok, mensaje = eliminar_facultad(facultad, request.user)
        (messages.success if ok else messages.error)(request, mensaje)
    return redirect("/academico/estructura/?tab=facultades")


# --- CRUD CARRERA ---
@login_required
@user_passes_test(es_coordinador_o_admin)
def carrera_crear(request):
    form = CarreraForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        carrera = form.save()
        registrar_auditoria(request.user, "carrera", carrera.id, "INSERT", f"Creada carrera {carrera.codigo}")
        messages.success(request, f"Carrera '{carrera.nombre}' registrada exitosamente.")
        return redirect("/academico/estructura/?tab=carreras")
    return render(request, "academico/estructura/carrera_form.html", {"form": form, "accion": "Registrar"})


@login_required
@user_passes_test(es_coordinador_o_admin)
def carrera_editar(request, pk):
    carrera = get_object_or_404(Carrera, pk=pk)
    form = CarreraForm(request.POST or None, instance=carrera)
    if request.method == "POST" and form.is_valid():
        carrera = form.save()
        registrar_auditoria(request.user, "carrera", carrera.id, "UPDATE", f"Actualizada carrera {carrera.codigo}")
        messages.success(request, f"Carrera '{carrera.nombre}' actualizada exitosamente.")
        return redirect("/academico/estructura/?tab=carreras")
    return render(request, "academico/estructura/carrera_form.html", {"form": form, "accion": "Editar", "objeto": carrera})


@login_required
@user_passes_test(es_coordinador_o_admin)
def carrera_eliminar(request, pk):
    if request.method == "POST":
        carrera = get_object_or_404(Carrera, pk=pk)
        ok, mensaje = eliminar_carrera(carrera, request.user)
        (messages.success if ok else messages.error)(request, mensaje)
    return redirect("/academico/estructura/?tab=carreras")

@login_required
@user_passes_test(es_coordinador_o_admin)
def oferta_index(request):
    tab = request.GET.get("tab", "planes")
    q = request.GET.get("q", "").strip()
    carrera_id = request.GET.get("carrera", "").strip()
    plan_id = request.GET.get("plan", "").strip()

    planes_qs = (
        PlanEstudio.objects.select_related("carrera", "carrera__facultad")
        .annotate(total_cursos=Count("cursos"))
        .order_by("carrera__codigo", "-anio_vigencia", "codigo")
    )
    cursos_qs = (
        Curso.objects.select_related("plan_estudio", "plan_estudio__carrera")
        .order_by("plan_estudio__codigo", "nivel", "codigo")
    )

    if carrera_id.isdigit():
        planes_qs = planes_qs.filter(carrera_id=int(carrera_id))
        cursos_qs = cursos_qs.filter(plan_estudio__carrera_id=int(carrera_id))

    if plan_id.isdigit():
        cursos_qs = cursos_qs.filter(plan_estudio_id=int(plan_id))

    if q:
        planes_qs = planes_qs.filter(
            Q(codigo__icontains=q) | Q(nombre__icontains=q) | Q(carrera__nombre__icontains=q)
        )
        cursos_qs = cursos_qs.filter(
            Q(codigo__icontains=q) | Q(nombre__icontains=q) | Q(plan_estudio__codigo__icontains=q)
        )

    context = {
        "tab": tab,
        "q": q,
        "carrera_id": carrera_id,
        "plan_id": plan_id,
        "carreras": Carrera.objects.filter(activo=True).order_by("nombre"),
        "planes_filtro": PlanEstudio.objects.select_related("carrera").order_by("codigo"),
        "planes_list": planes_qs,
        "cursos_list": cursos_qs,
    }
    return render(request, "academico/oferta/index.html", context)


# --- CRUD PLAN DE ESTUDIO ---
@login_required
@user_passes_test(es_coordinador_o_admin)
def plan_crear(request):
    form = PlanEstudioForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        plan = form.save()
        registrar_auditoria(request.user, "plan_estudio", plan.id, "INSERT", f"Creado plan {plan.codigo}")
        messages.success(request, f"Plan de estudio '{plan.nombre}' registrado exitosamente.")
        return redirect("/academico/oferta/?tab=planes")
    return render(request, "academico/oferta/plan_form.html", {"form": form, "accion": "Registrar"})


@login_required
@user_passes_test(es_coordinador_o_admin)
def plan_editar(request, pk):
    plan = get_object_or_404(PlanEstudio, pk=pk)
    form = PlanEstudioForm(request.POST or None, instance=plan)
    if request.method == "POST" and form.is_valid():
        plan = form.save()
        registrar_auditoria(request.user, "plan_estudio", plan.id, "UPDATE", f"Actualizado plan {plan.codigo}")
        messages.success(request, f"Plan de estudio '{plan.nombre}' actualizado exitosamente.")
        return redirect("/academico/oferta/?tab=planes")
    return render(request, "academico/oferta/plan_form.html", {"form": form, "accion": "Editar", "objeto": plan})


@login_required
@user_passes_test(es_coordinador_o_admin)
def plan_eliminar(request, pk):
    if request.method == "POST":
        plan = get_object_or_404(PlanEstudio, pk=pk)
        ok, mensaje = eliminar_plan_estudio(plan, request.user)
        (messages.success if ok else messages.error)(request, mensaje)
    return redirect("/academico/oferta/?tab=planes")


# --- CRUD CURSO ---
@login_required
@user_passes_test(es_coordinador_o_admin)
def curso_crear(request):
    initial = {}
    if request.GET.get("plan", "").isdigit():
        initial["plan_estudio"] = int(request.GET["plan"])
    form = CursoForm(request.POST or None, initial=initial)
    if request.method == "POST" and form.is_valid():
        curso = form.save()
        registrar_auditoria(request.user, "curso", curso.id, "INSERT", f"Creado curso {curso.codigo}")
        messages.success(request, f"Curso '{curso.codigo} - {curso.nombre}' registrado exitosamente.")
        return redirect(f"/academico/oferta/?tab=cursos&plan={curso.plan_estudio_id}")
    return render(request, "academico/oferta/curso_form.html", {"form": form, "accion": "Registrar"})


@login_required
@user_passes_test(es_coordinador_o_admin)
def curso_editar(request, pk):
    curso = get_object_or_404(Curso, pk=pk)
    form = CursoForm(request.POST or None, instance=curso)
    if request.method == "POST" and form.is_valid():
        curso = form.save()
        registrar_auditoria(request.user, "curso", curso.id, "UPDATE", f"Actualizado curso {curso.codigo}")
        messages.success(request, f"Curso '{curso.codigo} - {curso.nombre}' actualizado exitosamente.")
        return redirect(f"/academico/oferta/?tab=cursos&plan={curso.plan_estudio_id}")
    return render(request, "academico/oferta/curso_form.html", {"form": form, "accion": "Editar", "objeto": curso})


@login_required
@user_passes_test(es_coordinador_o_admin)
def curso_eliminar(request, pk):
    if request.method == "POST":
        curso = get_object_or_404(Curso, pk=pk)
        plan_id = curso.plan_estudio_id
        ok, mensaje = eliminar_curso(curso, request.user)
        (messages.success if ok else messages.error)(request, mensaje)
        return redirect(f"/academico/oferta/?tab=cursos&plan={plan_id}")
    return redirect("/academico/oferta/?tab=cursos")
