"""Flujo de estados del horario (HU13 / SIPAD-126)."""
import json

from django.contrib.auth.models import Group, User
from django.test import TestCase
from django.urls import reverse

from auditoria.models import Auditoria
from seguridad.models import CarreraAsignada

from .motor.choques import obtener_horarios_vigentes_periodo
from .services import (
    aprobar_horario_servicio,
    crear_nueva_version_servicio,
    publicar_horario_servicio,
    rechazar_horario_servicio,
)
from .tests import EscenarioChoquesHU11, H


class FlujoEstadosSIPAD126Tests(EscenarioChoquesHU11, TestCase):
    def setUp(self):
        super().setUp()
        self.coordinador = self.usuario("coord_126", "Coordinador académico")
        self.director = self.usuario("dir_126", "Director de carrera")
        for carrera in (self.carrera_sw, self.carrera_cd):
            CarreraAsignada.objects.create(usuario=self.director, carrera=carrera)
        self.docente_user = self.usuario("docente_126", "Docente")

    def usuario(self, nombre, rol):
        usuario = User.objects.create_user(username=nombre, password="Password123!")
        usuario.groups.add(Group.objects.get(name=rol))
        return usuario

    def propuesta(self, estado="Borrador", version=1, carrera=None, dia=1):
        carrera = carrera or self.carrera_sw
        horario = self.Horario.objects.create(
            periodo=self.periodo, carrera=carrera, version=version, estado=estado,
        )
        if carrera == self.carrera_sw:
            self.AsignacionHorario.objects.create(
                horario=horario, paralelo=self.par_sw_1, docente=self.doc_1, recurso=self.aula_1,
                dia_semana=dia, hora_inicio=H(8, 0), hora_fin=H(10, 0),
            )
            self.AsignacionHorario.objects.create(
                horario=horario, paralelo=self.par_sw_2, docente=self.doc_2, recurso=self.aula_2,
                dia_semana=dia + 1, hora_inicio=H(8, 0), hora_fin=H(10, 0),
            )
        else:
            self.AsignacionHorario.objects.create(
                horario=horario, paralelo=self.par_cd_1, docente=self.doc_1, recurso=self.aula_1,
                dia_semana=dia, hora_inicio=H(8, 0), hora_fin=H(10, 0),
            )
        return horario

    def test_flujo_completo_por_la_api(self):
        horario = self.propuesta()
        self.client.force_login(self.coordinador)
        enviado = self.client.post(reverse("horario_enviar_revision", args=[horario.pk]))
        self.assertEqual(enviado.status_code, 200)
        horario.refresh_from_db()
        self.assertEqual(horario.estado, "En revisión")

        self.client.force_login(self.director)
        aprobado = self.client.post(reverse("horario_aprobar", args=[horario.pk]))
        self.assertEqual(aprobado.status_code, 200)
        horario.refresh_from_db()
        self.assertEqual(horario.estado, "Aprobado")

        self.client.force_login(self.coordinador)
        publicado = self.client.post(reverse("horario_publicar", args=[horario.pk]))
        self.assertEqual(publicado.status_code, 200)
        horario.refresh_from_db()
        self.assertEqual(horario.estado, "Publicado")
        self.assertEqual(
            list(obtener_horarios_vigentes_periodo(self.periodo.pk)),
            [horario],
        )
        acciones = set(Auditoria.objects.filter(entidad="horario").values_list("accion", flat=True))
        self.assertEqual(acciones, {"ENVIAR_REVISION", "APROBAR", "PUBLICAR"})

    def test_el_rechazo_exige_observacion_y_abre_un_borrador(self):
        horario = self.propuesta(estado="En revisión")
        self.client.force_login(self.director)
        vacio = self.client.post(
            reverse("horario_rechazar", args=[horario.pk]),
            data=json.dumps({"observacion": "   "}),
            content_type="application/json",
        )
        self.assertEqual(vacio.status_code, 400)
        horario.refresh_from_db()
        self.assertEqual(horario.estado, "En revisión")

        rechazo = self.client.post(
            reverse("horario_rechazar", args=[horario.pk]),
            data=json.dumps({"observacion": "El paralelo de Bases de Datos queda muy tarde."}),
            content_type="application/json",
        )
        self.assertEqual(rechazo.status_code, 200)
        horario.refresh_from_db()
        nueva = self.Horario.objects.get(pk=rechazo.json()["nueva_version_id"])
        self.assertEqual(horario.estado, "Rechazado")
        self.assertIn("Bases de Datos", horario.observacion)
        self.assertEqual(nueva.estado, "Borrador")
        self.assertEqual(nueva.version, 2)
        self.assertEqual(nueva.asignaciones.count(), 2)
        self.assertEqual(Auditoria.objects.filter(accion="RECHAZAR").count(), 1)

    def test_no_se_salta_estados_ni_se_cruza_el_rol(self):
        horario = self.propuesta(estado="En revisión")
        self.client.force_login(self.coordinador)
        self.assertEqual(self.client.post(reverse("horario_aprobar", args=[horario.pk])).status_code, 403)
        self.assertEqual(self.client.post(reverse("horario_publicar", args=[horario.pk])).status_code, 400)
        self.client.force_login(self.director)
        self.assertEqual(self.client.post(reverse("horario_publicar", args=[horario.pk])).status_code, 403)
        self.client.force_login(self.docente_user)
        self.assertEqual(self.client.post(reverse("horario_aprobar", args=[horario.pk])).status_code, 403)
        horario.refresh_from_db()
        self.assertEqual(horario.estado, "En revisión")

        self.client.logout()
        self.assertEqual(self.client.post(reverse("horario_aprobar", args=[horario.pk])).status_code, 401)

    def test_publicado_solo_cambia_con_una_version_que_no_lo_reemplaza_hasta_publicarse(self):
        publicado = self.propuesta(estado="Publicado")
        resultado = crear_nueva_version_servicio(horario_id=publicado.pk, usuario=self.coordinador)
        self.assertTrue(resultado["creado"])
        publicado.refresh_from_db()
        self.assertEqual(publicado.estado, "Publicado")
        self.assertEqual(list(obtener_horarios_vigentes_periodo(self.periodo.pk)), [publicado])

        correccion = self.Horario.objects.get(pk=resultado["horario_id"])
        self.assertEqual(correccion.estado, "Borrador")
        self.assertEqual(correccion.asignaciones.count(), 2)
        repetido = crear_nueva_version_servicio(horario_id=publicado.pk, usuario=self.coordinador)
        self.assertFalse(repetido["creado"])
        self.assertIn("sigue vigente", repetido["motivo"])

        correccion.estado = "En revisión"
        correccion.save(update_fields=["estado"])
        aprobado = aprobar_horario_servicio(horario_id=correccion.pk, usuario=self.director)
        self.assertTrue(aprobado["aprobado"])
        publicacion = publicar_horario_servicio(horario_id=correccion.pk, usuario=self.coordinador)
        self.assertTrue(publicacion["publicado"])
        self.assertEqual(publicacion["reemplaza_horario_id"], publicado.pk)
        self.assertEqual(list(obtener_horarios_vigentes_periodo(self.periodo.pk)), [correccion])
        publicado.refresh_from_db()
        self.assertEqual(publicado.estado, "Publicado")

    def test_rechazar_requiere_una_observacion_de_tipo_texto(self):
        horario = self.propuesta(estado="En revisión")
        self.client.force_login(self.director)
        respuesta = self.client.post(
            reverse("horario_rechazar", args=[horario.pk]),
            data=json.dumps({"observacion": 15}),
            content_type="application/json",
        )
        self.assertEqual(respuesta.status_code, 400)
        horario.refresh_from_db()
        self.assertEqual(horario.estado, "En revisión")
        self.assertFalse(Auditoria.objects.filter(accion="RECHAZAR").exists())

    def test_publicacion_posterior_bloquea_las_acciones_sobre_versiones_anteriores(self):
        anterior = self.propuesta(estado="Publicado", version=1)
        borrador = self.propuesta(estado="Borrador", version=2)
        en_revision = self.propuesta(estado="En revisión", version=3)
        aprobado = self.propuesta(estado="Aprobado", version=4)
        vigente = self.propuesta(estado="Publicado", version=5)

        for accion, horario, usuario, datos in (
            ("horario_nueva_version", anterior, self.coordinador, {}),
            ("horario_enviar_revision", borrador, self.coordinador, {}),
            ("horario_aprobar", en_revision, self.director, {}),
            ("horario_rechazar", en_revision, self.director, {"observacion": "Revisar."}),
            ("horario_publicar", aprobado, self.coordinador, {}),
        ):
            with self.subTest(accion=accion):
                estado = horario.estado
                self.client.force_login(usuario)
                respuesta = self.client.post(reverse(accion, args=[horario.pk]), datos)
                self.assertEqual(respuesta.status_code, 400)
                self.assertIn("versión publicada posterior", respuesta.json()["motivo"])
                horario.refresh_from_db()
                self.assertEqual(horario.estado, estado)

        self.assertEqual(self.Horario.objects.filter(carrera=self.carrera_sw).count(), 5)
        self.assertEqual(list(obtener_horarios_vigentes_periodo(self.periodo.pk)), [vigente])
        self.assertFalse(Auditoria.objects.exists())

    def test_enviar_a_revision_devuelve_403_para_direccion(self):
        horario = self.propuesta()
        self.client.force_login(self.director)
        respuesta = self.client.post(reverse("horario_enviar_revision", args=[horario.pk]))
        self.assertEqual(respuesta.status_code, 403)
        horario.refresh_from_db()
        self.assertEqual(horario.estado, "Borrador")

    def test_bloquea_choque_interno_paralelo_pendiente_y_otra_carrera(self):
        incompleto = self.propuesta(estado="En revisión")
        incompleto.asignaciones.filter(paralelo=self.par_sw_2).delete()
        pendiente = aprobar_horario_servicio(horario_id=incompleto.pk, usuario=self.director)
        self.assertFalse(pendiente["aprobado"])
        self.assertEqual(pendiente["pendientes"][0]["curso"], "ISW102")

        cruzado = self.propuesta(estado="En revisión", version=2)
        self.AsignacionHorario.objects.filter(horario=cruzado, paralelo=self.par_sw_2).update(
            dia_semana=1, docente=self.doc_1, recurso=self.aula_1,
        )
        choque = aprobar_horario_servicio(horario_id=cruzado.pk, usuario=self.director)
        self.assertFalse(choque["aprobado"])
        self.assertGreater(choque["total_choques"], 0)

        self.propuesta(estado="Publicado", version=1, carrera=self.carrera_cd, dia=1)
        ajeno = self.propuesta(estado="En revisión", version=3)
        bloqueado = aprobar_horario_servicio(horario_id=ajeno.pk, usuario=self.director)
        self.assertFalse(bloqueado["aprobado"])
        self.assertGreater(bloqueado["total_choques"], 0)

    def test_la_pantalla_encuentra_los_servicios(self):
        from . import services

        for nombre in (
            "aprobar_horario_servicio",
            "rechazar_horario_servicio",
            "publicar_horario_servicio",
            "crear_nueva_version_servicio",
        ):
            self.assertTrue(callable(getattr(services, nombre)))
