import datetime
import json

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.test import TestCase
from django.urls import reverse

from academico.models import Carrera, Facultad, Institucion, PeriodoAcademico

from .models import ReglaAsignacion


class ApiReglasHU16Tests(TestCase):
    @classmethod
    def setUpTestData(cls):
        User = get_user_model()
        cls.coordinador = User.objects.create_user("coord.reglas", password="Clave.Segura123")
        cls.coordinador.groups.add(Group.objects.get(name="Coordinador académico"))
        cls.director = User.objects.create_user("director.reglas", password="Clave.Segura123")
        cls.director.groups.add(Group.objects.get(name="Director de carrera"))
        cls.docente = User.objects.create_user("docente.reglas", password="Clave.Segura123")
        cls.docente.groups.add(Group.objects.get(name="Docente"))
        institucion = Institucion.objects.create(nombre="UEES")
        facultad = Facultad.objects.create(institucion=institucion, codigo="FSI", nombre="Sistemas")
        cls.carrera = Carrera.objects.create(facultad=facultad, codigo="ISW", nombre="Software")
        cls.periodo = PeriodoAcademico.objects.create(
            codigo="2027-1",
            fecha_inicio=datetime.date(2027, 4, 5),
            fecha_fin=datetime.date(2027, 8, 20),
        )

    def test_consulta_y_modifica_las_tres_reglas_base(self):
        self.client.force_login(self.coordinador)
        codigos = ("MAX_HORAS_CONTINUAS", "PAUSA_MINIMA", "DURACION_HORA_ACADEMICA")
        for codigo in codigos:
            respuesta = self.client.get(reverse("regla_lista"), {"codigo": codigo})
            self.assertEqual(respuesta.status_code, 200)
            reglas = respuesta.json()["reglas"]
            self.assertEqual(len(reglas), 1)
            self.assertEqual(reglas[0]["codigo"], codigo)
        regla = ReglaAsignacion.objects.get(codigo="MAX_HORAS_CONTINUAS", periodo=None, carrera=None)
        respuesta = self.client.post(
            reverse("regla_modificar", args=[regla.pk]),
            data=json.dumps({"valor": "3", "activa": True}),
            content_type="application/json",
        )
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta.json()["regla"]["valor_tipado"], 3)
        respuesta = self.client.post(
            reverse("regla_modificar", args=[regla.pk]),
            data=json.dumps({"activa": False}),
            content_type="application/json",
        )
        regla.refresh_from_db()
        self.assertFalse(regla.activa)
        self.assertFalse(respuesta.json()["regla"]["activa"])

    def test_rechaza_valor_que_no_coincide_con_el_tipo(self):
        self.client.force_login(self.coordinador)
        regla = ReglaAsignacion.objects.get(codigo="PAUSA_MINIMA", periodo=None, carrera=None)
        respuesta = self.client.post(
            reverse("regla_modificar", args=[regla.pk]),
            data=json.dumps({"valor": "quince"}),
            content_type="application/json",
        )
        self.assertEqual(respuesta.status_code, 400)
        regla.refresh_from_db()
        self.assertEqual(regla.valor, "15")
        booleana = ReglaAsignacion.objects.create(
            codigo="PERMITE_SABADO",
            nombre="Permite sábado",
            tipo="RESTRICCION",
            tipo_valor="BOOLEANO",
            valor="false",
        )
        respuesta = self.client.post(
            reverse("regla_modificar", args=[booleana.pk]),
            data=json.dumps({"valor": "true"}),
            content_type="application/json",
        )
        self.assertEqual(respuesta.status_code, 200)
        self.assertIs(respuesta.json()["regla"]["valor_tipado"], True)

    def test_la_regla_del_periodo_precede_a_la_general(self):
        self.client.force_login(self.coordinador)
        ReglaAsignacion.objects.create(
            codigo="MAX_HORAS_CONTINUAS",
            nombre="Máximo del período",
            tipo="RESTRICCION",
            tipo_valor="ENTERO",
            valor="2",
            periodo=self.periodo,
            carrera=self.carrera,
        )
        respuesta = self.client.get(
            reverse("regla_vigente"),
            {"codigo": "MAX_HORAS_CONTINUAS", "periodo": self.periodo.pk, "carrera": self.carrera.pk},
        )
        self.assertEqual(respuesta.json()["regla"]["valor"], "2")

    def test_reutiliza_rangos_del_motor_y_rechaza_estados_invalidos(self):
        self.client.force_login(self.coordinador)
        regla = ReglaAsignacion.objects.get(codigo="PAUSA_MINIMA")
        url = reverse("regla_modificar", args=[regla.pk])
        for datos in ({"valor": -5}, {"activa": "quizá"}, {"activa": []}, {"valor": None}):
            with self.subTest(datos=datos):
                respuesta = self.client.patch(url, datos, content_type="application/json")
                self.assertEqual(respuesta.status_code, 400)
                regla.refresh_from_db()
                self.assertEqual(regla.valor, "15")
                self.assertTrue(regla.activa)

    def test_array_json_y_filtros_invalidos(self):
        self.client.force_login(self.coordinador)
        regla = ReglaAsignacion.objects.create(
            codigo="DIAS", nombre="Días", tipo="RESTRICCION", tipo_valor="LISTA", valor="[]",
        )
        url = reverse("regla_modificar", args=[regla.pk])
        respuesta = self.client.patch(url, {"valor": ["LUNES", "MIÉRCOLES"]}, content_type="application/json")
        self.assertEqual(respuesta.status_code, 200)
        regla.refresh_from_db()
        self.assertEqual(json.loads(regla.valor), ["LUNES", "MIÉRCOLES"])

        for ruta in ("regla_lista", "regla_vigente"):
            for dato in ("abc", "-1", "9" * 45):
                with self.subTest(ruta=ruta, dato=dato):
                    respuesta = self.client.get(reverse(ruta), {"codigo": "DIAS", "periodo": dato})
                    self.assertEqual(respuesta.status_code, 400)
                    self.assertIn("periodo", respuesta.json()["error"])

    def test_la_api_y_el_motor_omiten_la_misma_regla_invalida(self):
        self.client.force_login(self.coordinador)
        ReglaAsignacion.objects.create(
            codigo="PAUSA_MINIMA", nombre="Dato histórico", tipo="RESTRICCION",
            tipo_valor="ENTERO", valor="-5", periodo=self.periodo, carrera=self.carrera,
        )
        respuesta = self.client.get(reverse("regla_vigente"), {
            "codigo": "PAUSA_MINIMA", "periodo": self.periodo.pk, "carrera": self.carrera.pk,
        })
        self.assertEqual(respuesta.json()["regla"]["valor_tipado"], 15)

    def test_permisos_por_rol(self):
        regla = ReglaAsignacion.objects.get(codigo="DURACION_HORA_ACADEMICA", periodo=None, carrera=None)
        self.client.force_login(self.director)
        self.assertEqual(self.client.get(reverse("regla_detalle", args=[regla.pk])).status_code, 200)
        self.assertEqual(
            self.client.post(
                reverse("regla_modificar", args=[regla.pk]),
                data=json.dumps({"valor": "45"}),
                content_type="application/json",
            ).status_code,
            403,
        )
        self.client.force_login(self.docente)
        self.assertEqual(self.client.get(reverse("regla_lista")).status_code, 403)
        self.client.logout()
        self.assertEqual(self.client.get(reverse("regla_lista")).status_code, 401)
