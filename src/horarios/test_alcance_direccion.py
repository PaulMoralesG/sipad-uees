"""Dirección de carrera solo ve y decide sobre sus carreras en aprobar y publicar (SIPAD-127, RG-06)."""
from django.contrib.auth.models import Group, User
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse

from seguridad.models import CarreraAsignada

from . import aprobacion
from .tests import EscenarioChoquesHU11


class AlcanceDireccionTests(EscenarioChoquesHU11, TestCase):
    def setUp(self):
        super().setUp()
        self.h_sw = self.Horario.objects.create(periodo=self.periodo, carrera=self.carrera_sw, version=1, estado="En revisión")
        self.h_cd = self.Horario.objects.create(periodo=self.periodo, carrera=self.carrera_cd, version=1, estado="En revisión")
        self.director_sw = self.usuario("dir_sw", "Director de carrera")
        CarreraAsignada.objects.create(usuario=self.director_sw, carrera=self.carrera_sw)
        self.client.force_login(self.director_sw)

    def usuario(self, nombre, rol):
        usuario = User.objects.create_user(username=nombre, password="Password123!")
        usuario.groups.add(Group.objects.get(name=rol))
        return usuario

    def accion(self, horario, clave, datos=None):
        return self.client.post(reverse("horarios:aprobacion_accion", args=[horario.pk, clave]), datos or {})

    def test_la_lista_solo_trae_las_carreras_asignadas(self):
        respuesta = self.client.get(reverse("horarios:aprobacion_lista"))

        self.assertEqual([h.pk for h in respuesta.context["horarios"]], [self.h_sw.pk])

    def test_el_detalle_de_otra_carrera_se_niega(self):
        self.assertEqual(self.client.get(reverse("horarios:aprobacion_detalle", args=[self.h_cd.pk])).status_code, 403)
        self.assertEqual(self.client.get(reverse("horarios:aprobacion_detalle", args=[self.h_sw.pk])).status_code, 200)

    def test_no_puede_decidir_sobre_otra_carrera(self):
        for clave, datos in (("aprobar", {}), ("rechazar", {"observacion": "No."})):
            self.assertEqual(self.accion(self.h_cd, clave, datos).status_code, 403)

        self.h_cd.refresh_from_db()
        self.assertEqual(self.h_cd.estado, "En revisión")

    def test_con_varias_carreras_ve_todas_las_suyas(self):
        CarreraAsignada.objects.create(usuario=self.director_sw, carrera=self.carrera_cd)

        respuesta = self.client.get(reverse("horarios:aprobacion_lista"))

        self.assertEqual({h.pk for h in respuesta.context["horarios"]}, {self.h_sw.pk, self.h_cd.pk})

    def test_un_director_sin_carreras_no_ve_nada_y_se_le_avisa(self):
        self.client.force_login(self.usuario("dir_nuevo", "Director de carrera"))

        respuesta = self.client.get(reverse("horarios:aprobacion_lista"))

        self.assertEqual(respuesta.context["horarios"], [])
        self.assertContains(respuesta, "Todavía no tienes carreras asignadas")
        self.assertEqual(self.accion(self.h_sw, "aprobar").status_code, 403)

    def test_coordinacion_y_administracion_ven_todas(self):
        for nombre, rol in (("coord_alc", "Coordinador académico"), ("admin_alc", "Administrador")):
            self.client.force_login(self.usuario(nombre, rol))
            respuesta = self.client.get(reverse("horarios:aprobacion_lista"))
            self.assertEqual({h.pk for h in respuesta.context["horarios"]}, {self.h_sw.pk, self.h_cd.pk})

    def test_el_servicio_tambien_rechaza_la_otra_carrera(self):
        ok, mensaje = aprobacion.ejecutar("aprobar", self.h_cd, self.director_sw)

        self.assertFalse(ok)
        self.assertEqual(mensaje, aprobacion.MENSAJE_FUERA_DE_ALCANCE)

    def test_no_se_asigna_dos_veces_la_misma_carrera(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            CarreraAsignada.objects.create(usuario=self.director_sw, carrera=self.carrera_sw)

    def test_los_servicios_de_aprobar_y_rechazar_respetan_la_carrera(self):
        from .services import aprobar_horario_servicio, rechazar_horario_servicio

        aprobado = aprobar_horario_servicio(horario_id=self.h_cd.pk, usuario=self.director_sw)
        rechazado = rechazar_horario_servicio(horario_id=self.h_cd.pk, usuario=self.director_sw, observacion="No.")

        for resultado, clave in ((aprobado, "aprobado"), (rechazado, "rechazado")):
            self.assertFalse(resultado[clave])
            self.assertIs(resultado["permiso"], False)
        self.h_cd.refresh_from_db()
        self.assertEqual(self.h_cd.estado, "En revisión")

    def test_la_api_responde_403_para_otra_carrera(self):
        otra = self.client.post(reverse("horario_aprobar", args=[self.h_cd.pk]))
        self.assertEqual(otra.status_code, 403)
        self.h_cd.refresh_from_db()
        self.assertEqual(self.h_cd.estado, "En revisión")

        otra = self.client.post(reverse("horario_rechazar", args=[self.h_cd.pk]), {"observacion": "No."})
        self.assertEqual(otra.status_code, 403)

    def test_direccion_y_coordinacion_conservan_su_alcance_por_accion(self):
        self.director_sw.groups.add(Group.objects.get(name="Coordinador académico"))
        self.assertTrue(aprobacion.puede_ver(self.director_sw, self.h_cd))
        self.assertFalse(aprobacion.acciones_disponibles(self.director_sw, self.h_cd))
        self.assertEqual(
            {accion["clave"] for accion in aprobacion.acciones_disponibles(self.director_sw, self.h_sw)},
            {"aprobar", "rechazar"},
        )
        otra = self.client.post(
            reverse("horario_rechazar", args=[self.h_cd.pk]), {"observacion": "Revisión"}
        )
        propia = self.client.post(
            reverse("horario_rechazar", args=[self.h_sw.pk]), {"observacion": "Revisión"}
        )
        self.assertEqual(otra.status_code, 403)
        self.assertEqual(propia.status_code, 200)
        self.h_cd.refresh_from_db()
        self.assertEqual(self.h_cd.estado, "En revisión")

