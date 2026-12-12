"""Pantalla de ajuste manual de horario según el wireframe HU12 (SIPAD-124)."""
from django.contrib.auth.models import Group, User
from django.test import TestCase
from django.urls import reverse

from auditoria.models import Auditoria
from disponibilidad.models import DisponibilidadDocente

from .tests import EscenarioChoquesHU11, H


class PantallaAjusteTests(EscenarioChoquesHU11, TestCase):
    def setUp(self):
        super().setUp()
        self.coordinador = self.usuario("coord_124", "Coordinador académico")
        self.client.force_login(self.coordinador)
        self.borrador = self.Horario.objects.create(
            periodo=self.periodo, carrera=self.carrera_sw, version=1, estado="Borrador",
        )
        # b1: Lunes 07-09 en A-101. b2: Martes 07-09, también en A-101.
        self.b1 = self.bloque(self.par_sw_1, self.doc_1, self.aula_1, dia=1)
        self.b2 = self.bloque(self.par_sw_2, self.doc_2, self.aula_1, dia=2)
        DisponibilidadDocente.objects.bulk_create(
            DisponibilidadDocente(
                docente=docente, periodo=self.periodo, dia_semana=dia, hora_inicio=H(7), hora_fin=H(16),
            )
            for docente in (self.doc_1, self.doc_2) for dia in range(1, 6)
        )
        self.ajuste = reverse("horarios:ajuste", args=[self.borrador.pk])

    def usuario(self, nombre, rol):
        usuario = User.objects.create_user(username=nombre, password="Password123!")
        usuario.groups.add(Group.objects.get(name=rol))
        return usuario

    def bloque(self, paralelo, docente, aula, dia, inicio=7, fin=9, horario=None):
        return self.AsignacionHorario.objects.create(
            horario=horario or self.borrador, paralelo=paralelo, docente=docente,
            recurso=aula, dia_semana=dia, hora_inicio=H(inicio), hora_fin=H(fin),
        )

    def publicado_de_otra_carrera(self, docente, aula, dia, inicio, fin):
        publicado = self.Horario.objects.create(
            periodo=self.periodo, carrera=self.carrera_cd, version=1, estado="Publicado",
        )
        return self.bloque(self.par_cd_1, docente, aula, dia, inicio, fin, horario=publicado)

    def mover(self, bloque, dia, hora, **extra):
        return self.client.post(
            reverse("horarios:ajuste_mover", args=[self.borrador.pk]),
            {"asignacion": bloque.pk, "dia": dia, "hora": hora}, **extra,
        )

    def accion(self, nombre):
        return self.client.post(reverse(f"horarios:ajuste_{nombre}", args=[self.borrador.pk]), follow=True)

    def pendientes(self):
        return self.client.session.get(f"ajuste_horario_{self.borrador.pk}", [])

    def test_la_pantalla_muestra_el_calendario_con_los_botones_sin_cambios(self):
        respuesta = self.client.get(self.ajuste)

        self.assertContains(respuesta, "Ajustar horario")
        self.assertContains(respuesta, "Arrastra un bloque de clase a otra franja.")
        self.assertContains(respuesta, 'draggable="true" data-id=', count=2)
        self.assertContains(respuesta, "Algoritmos (P01) · A-101")
        self.assertEqual(respuesta.context["horas_destino"], ["07:00"])
        self.assertContains(respuesta, 'aria-label="Mover Algoritmos (P01)"', count=2)
        # Deshacer y Guardar quedan en gris mientras no haya cambios.
        self.assertContains(respuesta, "disabled>&#8630; Deshacer", count=2)
        self.assertContains(respuesta, "disabled>Guardar horario", count=2)

    def test_un_movimiento_valido_queda_pendiente_y_no_toca_la_base(self):
        respuesta = self.mover(self.b1, 3, "09:00", follow=True)

        self.assertContains(respuesta, "Movimiento válido: Algoritmos (P01) pasó a Miércoles 09:00. Sin choques.")
        self.assertContains(respuesta, "Algoritmos (P01) · A-101 (movido)")
        self.assertContains(respuesta, "1 cambio pendiente.")
        self.assertEqual(len(self.pendientes()), 1)
        self.b1.refresh_from_db()
        self.assertEqual((self.b1.dia_semana, self.b1.hora_inicio), (1, H(7)))
        self.assertNotContains(respuesta, "disabled>Guardar horario")

    def test_un_choque_de_aula_devuelve_el_bloque_a_su_lugar(self):
        respuesta = self.mover(self.b1, 2, "07:00", follow=True)

        self.assertContains(
            respuesta, "Choque: el aula A-101 ya está ocupada el Martes 07:00. El bloque vuelve a su lugar.",
        )
        self.assertEqual(self.pendientes(), [])
        self.assertNotContains(respuesta, "(movido)")

    def test_un_choque_de_docente_con_un_horario_vigente_se_explica(self):
        self.publicado_de_otra_carrera(self.doc_1, self.aula_2, dia=3, inicio=9, fin=11)

        respuesta = self.mover(self.b1, 3, "10:00", follow=True)

        self.assertContains(respuesta, "Choque: el docente Luis Pérez ya tiene clase el Miércoles 09:00.")
        self.assertEqual(self.pendientes(), [])

    def test_la_revision_considera_los_movimientos_pendientes(self):
        self.mover(self.b2, 4, "09:00")

        respuesta = self.mover(self.b1, 2, "07:00", follow=True)

        self.assertContains(respuesta, "Algoritmos (P01) pasó a Martes 07:00. Sin choques.")
        self.assertEqual([p["id"] for p in self.pendientes()], [self.b2.pk, self.b1.pk])

    def test_probar_responde_sin_guardar(self):
        url = reverse("horarios:ajuste_probar", args=[self.borrador.pk])
        valido = self.client.get(url, {"asignacion": self.b1.pk, "dia": 3, "hora": "09:00"}).json()
        choque = self.client.get(url, {"asignacion": self.b1.pk, "dia": 2, "hora": "07:00"}).json()
        igual = self.client.get(url, {"asignacion": self.b1.pk, "dia": 1, "hora": "07:00"}).json()
        invalido = self.client.get(url, {"asignacion": "x"}).json()

        self.assertEqual(valido["estado"], "valido")
        self.assertEqual(choque["estado"], "choque")
        self.assertIn("el aula A-101 ya está ocupada", choque["mensaje"])
        self.assertEqual((igual["estado"], igual["mensaje"]), ("igual", ""))
        self.assertEqual(invalido["estado"], "error")
        self.assertEqual(self.pendientes(), [])

    def test_avisa_y_conserva_el_bloque_fuera_de_disponibilidad(self):
        url = reverse("horarios:ajuste_probar", args=[self.borrador.pk])
        respuesta = self.client.get(url, {"asignacion": self.b1.pk, "dia": 3, "hora": "15:00"}).json()

        self.assertEqual(respuesta["estado"], "error")
        self.assertIn("no tiene disponibilidad", respuesta["mensaje"])
        self.assertContains(self.mover(self.b1, 3, "15:00", follow=True), "no tiene disponibilidad")
        self.assertEqual(self.pendientes(), [])
        self.b1.refresh_from_db()
        self.assertEqual((self.b1.dia_semana, self.b1.hora_inicio, self.b1.hora_fin), (1, H(7), H(9)))

    def test_guardar_revalida_si_se_retiro_la_disponibilidad(self):
        self.mover(self.b1, 3, "09:00")
        self.mover(self.b2, 4, "11:00")
        self.assertEqual(len(self.pendientes()), 2)
        DisponibilidadDocente.objects.filter(docente=self.doc_2, periodo=self.periodo, dia_semana=4).delete()

        self.assertContains(self.accion("guardar"), "no tiene disponibilidad")
        self.b1.refresh_from_db()
        self.b2.refresh_from_db()
        self.assertEqual((self.b1.dia_semana, self.b1.hora_inicio), (1, H(7)))
        self.assertEqual((self.b2.dia_semana, self.b2.hora_inicio), (2, H(7)))
        self.assertFalse(Auditoria.objects.filter(entidad="horario", accion="MODIFICAR").exists())

    def test_no_se_puede_terminar_despues_de_medianoche(self):
        respuesta = self.mover(self.b1, 3, "23:00", follow=True)
        self.assertContains(respuesta, "La clase terminaría después de medianoche.")

    def test_deshacer_revierte_solo_el_ultimo_cambio(self):
        self.mover(self.b1, 3, "09:00")
        self.mover(self.b2, 4, "09:00")

        respuesta = self.accion("deshacer")

        self.assertContains(respuesta, "Se deshizo el último cambio: Bases de Datos (P01) volvió al Martes 07:00.")
        self.assertEqual([p["id"] for p in self.pendientes()], [self.b1.pk])
        self.assertContains(self.accion("deshacer"), "Se deshizo el último cambio: Algoritmos (P01) volvió al Lunes 07:00.")
        self.assertContains(self.accion("deshacer"), "No hay cambios para deshacer.")

    def test_guardar_aplica_los_cambios_y_deja_la_bitacora(self):
        self.mover(self.b1, 3, "09:00")
        self.mover(self.b2, 4, "11:00")

        respuesta = self.accion("guardar")

        self.assertContains(respuesta, "Horario guardado: 2 cambio(s) aplicados a la versión 1 en Borrador.")
        self.assertEqual(self.pendientes(), [])
        self.b1.refresh_from_db()
        self.b2.refresh_from_db()
        self.assertEqual((self.b1.dia_semana, self.b1.hora_inicio, self.b1.hora_fin), (3, H(9), H(11)))
        self.assertEqual((self.b2.dia_semana, self.b2.hora_inicio, self.b2.hora_fin), (4, H(11), H(13)))
        registro = Auditoria.objects.get(entidad="horario", usuario=self.coordinador)
        self.assertEqual(registro.accion, "MODIFICAR")
        self.assertIn("2 cambio(s)", registro.detalle)

    def test_guardar_no_sobrescribe_el_cambio_de_otra_sesion(self):
        self.mover(self.b1, 3, "09:00")
        self.mover(self.b2, 5, "07:00")
        # Otra sesión guarda b1 mientras el movimiento sigue pendiente.
        self.AsignacionHorario.objects.filter(pk=self.b1.pk).update(dia_semana=4)

        respuesta = self.accion("guardar")

        self.assertContains(respuesta, "Algoritmos (P01) cambió en otra sesión.")
        self.b1.refresh_from_db()
        self.b2.refresh_from_db()
        self.assertEqual((self.b1.dia_semana, self.b2.dia_semana), (4, 2))
        self.assertEqual([p["id"] for p in self.pendientes()], [self.b2.pk])
        self.assertFalse(Auditoria.objects.filter(entidad="horario").exists())

    def test_guardar_dos_movimientos_seguidos_del_mismo_bloque(self):
        self.mover(self.b1, 3, "09:00")
        self.mover(self.b1, 4, "09:00")

        self.accion("guardar")

        self.b1.refresh_from_db()
        self.assertEqual((self.b1.dia_semana, self.b1.hora_inicio), (4, H(9)))

    def test_guardar_aplica_todo_o_nada(self):
        self.mover(self.b1, 3, "09:00")
        self.mover(self.b2, 4, "09:00")
        # Después de revisar, otra persona ocupa la franja del segundo movimiento.
        self.publicado_de_otra_carrera(self.doc_2, self.aula_2, dia=4, inicio=9, fin=11)

        respuesta = self.accion("guardar")

        self.assertContains(respuesta, "No se guardó ningún cambio.")
        self.assertContains(respuesta, "Bases de Datos (P01)")
        self.b1.refresh_from_db()
        self.assertEqual((self.b1.dia_semana, self.b1.hora_inicio), (1, H(7)))
        self.assertEqual(len(self.pendientes()), 2)
        self.assertFalse(Auditoria.objects.filter(entidad="horario").exists())

    def test_un_choque_existente_se_resuelve_al_mover_su_pareja(self):
        self.b2.dia_semana = 1
        self.b2.save()
        self.assertContains(self.client.get(self.ajuste), "Hay 1 choque en el horario")

        respuesta = self.mover(self.b2, 4, "09:00", follow=True)

        self.assertNotContains(respuesta, "en el horario (bloques en rojo)")
        self.assertEqual(respuesta.context["total_choques"], 0)

    def test_un_horario_que_no_es_borrador_no_se_edita(self):
        self.borrador.estado = "En revisión"
        self.borrador.save()

        pantalla = self.client.get(self.ajuste)
        movimiento = self.mover(self.b1, 3, "09:00", follow=True)
        prueba = self.client.get(
            reverse("horarios:ajuste_probar", args=[self.borrador.pk]),
            {"asignacion": self.b1.pk, "dia": 3, "hora": "09:00"},
        ).json()

        self.assertContains(pantalla, "Solo se pueden ajustar horarios en Borrador; este está En revisión.")
        self.assertNotContains(pantalla, 'draggable="true" data-id=')
        self.assertNotContains(pantalla, "Guardar horario")
        self.assertContains(movimiento, "Solo se pueden ajustar horarios en Borrador.")
        self.assertEqual(prueba["estado"], "error")
        self.assertEqual(self.pendientes(), [])

    def test_el_director_consulta_pero_no_ajusta(self):
        self.client.force_login(self.usuario("director_124", "Director de carrera"))

        pantalla = self.client.get(self.ajuste)

        self.assertContains(pantalla, "Solo se pueden ajustar horarios en Borrador y con el rol de Coordinación académica.")
        self.assertNotContains(pantalla, "Guardar horario")
        self.assertEqual(self.mover(self.b1, 3, "09:00").status_code, 403)
        self.assertEqual(self.client.post(reverse("horarios:ajuste_guardar", args=[self.borrador.pk])).status_code, 403)
        self.assertNotContains(self.client.get(reverse("horarios:calendario", args=[self.borrador.pk])), self.ajuste)

    def test_otros_roles_y_anonimos_no_entran(self):
        self.client.force_login(self.usuario("docente_124", "Docente"))
        self.assertNotEqual(self.client.get(self.ajuste).status_code, 200)
        self.assertEqual(self.mover(self.b1, 3, "09:00").status_code, 403)
        self.client.logout()
        self.assertIn("/login/", self.client.get(self.ajuste).url)

    def test_un_horario_vacio_orienta_y_no_muestra_la_cuadricula(self):
        from academico.models import Franja

        Franja.objects.create(jornada=self.jornada, hora_inicio=H(7), hora_fin=H(9))
        vacio = self.Horario.objects.create(
            periodo=self.periodo, carrera=self.carrera_sw, version=2, estado="Borrador",
        )
        publicado = self.Horario.objects.create(
            periodo=self.periodo, carrera=self.carrera_cd, version=2, estado="Publicado",
        )

        borrador = self.client.get(reverse("horarios:ajuste", args=[vacio.pk]))
        otro = self.client.get(reverse("horarios:ajuste", args=[publicado.pk]))

        for respuesta in (borrador, otro):
            self.assertContains(respuesta, "Este horario no tiene bloques asignados.")
            self.assertContains(respuesta, "Revisa si hay paralelos en la demanda.")
            self.assertContains(respuesta, "Carga la disponibilidad de los docentes dentro de la jornada")
            self.assertNotContains(respuesta, 'aria-label="Calendario semanal"')
        self.assertNotContains(self.client.get(self.ajuste), "Revisa si hay paralelos en la demanda.")

    def test_el_calendario_y_la_propuesta_enlazan_al_ajuste(self):
        for url in (
            reverse("horarios:calendario", args=[self.borrador.pk]),
            f"{reverse('horarios:index')}?horario_id={self.borrador.pk}",
        ):
            self.assertContains(self.client.get(url), f'href="{self.ajuste}"')
