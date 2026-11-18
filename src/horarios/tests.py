import datetime as dt

from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.test import SimpleTestCase, TestCase

from academico.models import Carrera, Facultad, Institucion, PeriodoAcademico

from .models import ReglaAsignacion
from .motor import se_solapan

H = dt.time


class ChoquesTests(SimpleTestCase):
    def test_solapamiento_mismo_dia(self):
        self.assertTrue(se_solapan(1, H(8), H(10), 1, H(9), H(11)))

    def test_franjas_contiguas_no_chocan(self):
        self.assertFalse(se_solapan(1, H(8), H(9), 1, H(9), H(10)))

    def test_distinto_dia_no_choca(self):
        self.assertFalse(se_solapan(1, H(8), H(10), 2, H(8), H(10)))


class ReglaAsignacionTests(TestCase):
    def test_reglas_base_cargadas_por_la_migracion(self):
        maximo = ReglaAsignacion.objects.get(codigo="MAX_HORAS_CONTINUAS", periodo=None, carrera=None)
        pausa = ReglaAsignacion.objects.get(codigo="PAUSA_MINIMA", periodo=None, carrera=None)
        hora = ReglaAsignacion.objects.get(codigo="DURACION_HORA_ACADEMICA", periodo=None, carrera=None)
        self.assertEqual(maximo.valor_tipado, 4)
        self.assertEqual(pausa.valor_tipado, 15)
        self.assertEqual((hora.valor_tipado, hora.unidad), (60, "minutos"))

    def test_unicidad_con_periodo_y_carrera_nulos(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            ReglaAsignacion.objects.create(
                codigo="MAX_HORAS_CONTINUAS", nombre="Duplicada", tipo="RESTRICCION",
                tipo_valor="ENTERO", valor="5",
            )

    def test_misma_regla_para_otra_carrera_si_se_permite(self):
        inst = Institucion.objects.create(nombre="UEES")
        fac = Facultad.objects.create(institucion=inst, codigo="F1", nombre="Facultad")
        carrera = Carrera.objects.create(facultad=fac, codigo="C1", nombre="Ingeniería")
        ReglaAsignacion.objects.create(
            codigo="MAX_HORAS_CONTINUAS", nombre="Específica", tipo="RESTRICCION",
            tipo_valor="ENTERO", valor="3", carrera=carrera,
        )
        with self.assertRaises(IntegrityError), transaction.atomic():
            ReglaAsignacion.objects.create(
                codigo="MAX_HORAS_CONTINUAS", nombre="Repetida", tipo="RESTRICCION",
                tipo_valor="ENTERO", valor="2", carrera=carrera,
            )

    def test_valor_se_convierte_segun_el_tipo(self):
        lista = ReglaAsignacion(codigo="X", nombre="x", tipo="PRIORIDAD", tipo_valor="LISTA", valor='["LUNES","MARTES"]')
        booleano = ReglaAsignacion(codigo="Y", nombre="y", tipo="PRIORIDAD", tipo_valor="BOOLEANO", valor="true")
        self.assertEqual(lista.valor_tipado, ["LUNES", "MARTES"])
        self.assertIs(booleano.valor_tipado, True)

    def test_valor_invalido_no_pasa_la_validacion(self):
        regla = ReglaAsignacion(codigo="Z", nombre="z", tipo="RESTRICCION", tipo_valor="ENTERO", valor="cuatro")
        with self.assertRaises(ValidationError):
            regla.full_clean()
