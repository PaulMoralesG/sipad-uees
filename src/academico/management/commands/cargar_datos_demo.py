"""Carga datos de ejemplo para probar SIPAD: python manage.py cargar_datos_demo"""
import datetime as dt

from django.core.management.base import BaseCommand
from django.db import transaction

from academico import models as m


class Command(BaseCommand):
    help = "Carga datos de demostración (institución, carreras, cursos, docentes, aulas y período)."

    @transaction.atomic
    def handle(self, *args, **opts):
        uees, _ = m.Institucion.objects.get_or_create(nombre="Universidad de Especialidades Espíritu Santo", defaults={"ruc": "0991313125001"})
        fac, _ = m.Facultad.objects.get_or_create(codigo="FSI", defaults={"institucion": uees, "nombre": "Facultad de Sistemas e Ingeniería"})
        dep, _ = m.Departamento.objects.get_or_create(facultad=fac, nombre="Departamento de Computación")
        car, _ = m.Carrera.objects.get_or_create(codigo="ISW", defaults={"facultad": fac, "nombre": "Ingeniería de Software"})
        campus, _ = m.Campus.objects.get_or_create(institucion=uees, nombre="Campus Samborondón", defaults={"ciudad": "Samborondón"})
        plan, _ = m.PlanEstudio.objects.get_or_create(codigo="ISW-2024", defaults={"carrera": car, "nombre": "Malla Ingeniería de Software 2026", "anio_vigencia": 2026})
        for nombre, ini, fin in [("Matutina", 7, 13), ("Vespertina", 13, 18), ("Nocturna", 18, 22)]:
            m.Jornada.objects.get_or_create(nombre=nombre, defaults={"hora_inicio": dt.time(ini), "hora_fin": dt.time(fin)})
        m.PeriodoAcademico.objects.get_or_create(codigo="2027-1", defaults={
            "fecha_inicio": dt.date(2027, 4, 5), "fecha_fin": dt.date(2027, 8, 20),
            "fecha_limite_disponibilidad": dt.date(2027, 3, 15)})
        cursos = [("ISW201", "Ingeniería de Software II", 4, 2, 1, 1, 5), ("BDD201", "Base de Datos II", 4, 2, 0, 2, 4),
                  ("PRG301", "Programación Web", 4, 2, 0, 2, 5), ("EST101", "Estadística", 3, 3, 0, 0, 3)]
        for cod, nom, cr, t, p, l, niv in cursos:
            c, _ = m.Curso.objects.get_or_create(codigo=cod, defaults={"nombre": nom, "creditos": cr, "horas_teoria": t, "horas_practica": p, "horas_laboratorio": l})
            m.PlanEstudioCurso.objects.get_or_create(plan_estudio=plan, curso=c, defaults={"nivel": niv})
        teoria, _ = m.TipoUso.objects.get_or_create(nombre="Teoría")
        lab, _ = m.TipoUso.objects.get_or_create(nombre="Laboratorio de cómputo")
        for cod, cap, tipo in [("A-101", 40, teoria), ("A-102", 35, teoria), ("LAB-1", 30, lab)]:
            r, _ = m.Recurso.objects.get_or_create(campus=campus, codigo=cod, defaults={"capacidad": cap})
            r.tipos_uso.add(tipo)
        for ced, nom, mail, carga in [("0911111111", "María Torres", "mtorres@uees.edu.ec", 20),
                                      ("0922222222", "Jorge Vera", "jvera@uees.edu.ec", 16)]:
            d, _ = m.Docente.objects.get_or_create(cedula=ced, defaults={"departamento": dep, "nombres": nom, "email": mail, "tipo_contrato": "Tiempo completo", "carga_maxima": carga})
            d.campus.add(campus)
        self.stdout.write(self.style.SUCCESS("Datos de demostración cargados."))
