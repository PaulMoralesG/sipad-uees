import datetime

from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.db.models.deletion import ProtectedError
from django.test import TestCase

from . import models


class AcademicoTests(TestCase):
    def setUp(self):
        self.inst = models.Institucion.objects.create(nombre="UEES")
        self.fac = models.Facultad.objects.create(institucion=self.inst, codigo="FSI", nombre="Sistemas")

    def test_codigo_facultad_unico(self):
        with self.assertRaises(IntegrityError):
            models.Facultad.objects.create(institucion=self.inst, codigo="FSI", nombre="Otra")

    def test_periodo_fechas_validas(self):
        p = models.PeriodoAcademico(codigo="2026-2", fecha_inicio=datetime.date(2026, 12, 1), fecha_fin=datetime.date(2026, 9, 1))
        with self.assertRaises(ValidationError):
            p.full_clean()

    def test_horas_semanales_del_curso(self):
        c = models.Curso.objects.create(codigo="ISW2", nombre="Ingeniería de Software II", creditos=4,
                                        horas_teoria=2, horas_practica=1, horas_laboratorio=1)
        self.assertEqual(c.horas_semanales, 4)


class CursoTipoUsoTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.curso = models.Curso.objects.create(codigo="QA-RF10", nombre="Curso de prueba", creditos=2)
        cls.teoria = models.TipoUso.objects.get(nombre="Teoría")
        cls.laboratorio = models.TipoUso.objects.get(nombre="Laboratorio de cómputo")

    def test_curso_admite_varios_tipos_de_uso(self):
        self.assertFalse(self.curso.tipos_uso_admitidos.exists())
        self.curso.tipos_uso_admitidos.add(self.teoria, self.laboratorio)

        self.assertCountEqual(self.curso.tipos_uso_admitidos.all(), [self.teoria, self.laboratorio])
        self.assertEqual(self.teoria.cursos.get(), self.curso)

    def test_relacion_curso_tipo_uso_es_unica(self):
        models.CursoTipoUso.objects.create(curso=self.curso, tipo_uso=self.teoria)

        with self.assertRaises(IntegrityError), transaction.atomic():
            models.CursoTipoUso.objects.create(curso=self.curso, tipo_uso=self.teoria)

    def test_tipo_uso_asignado_esta_protegido(self):
        self.curso.tipos_uso_admitidos.add(self.teoria)

        with self.assertRaises(ProtectedError):
            self.teoria.delete()

        self.curso.delete()
        self.assertFalse(models.CursoTipoUso.objects.exists())
        self.assertTrue(models.TipoUso.objects.filter(pk=self.teoria.pk).exists())
