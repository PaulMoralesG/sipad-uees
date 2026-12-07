from datetime import date, time

from django.test import TestCase
from django.urls import reverse

from academico.models import Carrera, Facultad, Institucion, PeriodoAcademico
from .models import ReglaAsignacion


class ParametrizacionReglasHU16Tests(TestCase):
    """Pruebas de aceptación para HU16 - Parametrizar reglas del generador (RF17)."""

    def setUp(self):
        from django.contrib.auth.models import Group, User
        from academico.models import Campus, Curso, Departamento, Docente, DocenteCurso, Jornada, Recurso, TipoUso
        from demanda.models import Demanda, Paralelo
        from disponibilidad.models import DisponibilidadDocente

        grupo = Group.objects.get(name="Coordinador académico")
        self.user = User.objects.create_user(username="coord_hu16", password="Password123!")
        self.user.groups.add(grupo)

        self.inst = Institucion.objects.create(nombre="UEES", ruc="0990000000001")
        self.fac = Facultad.objects.create(institucion=self.inst, codigo="FSI", nombre="Sistemas")
        self.dep = Departamento.objects.create(facultad=self.fac, nombre="Computación")
        self.campus = Campus.objects.create(institucion=self.inst, nombre="Samborondón")
        self.carrera = Carrera.objects.create(facultad=self.fac, codigo="ISW", nombre="Software")
        self.periodo = PeriodoAcademico.objects.create(
            codigo="2027-1", fecha_inicio=date(2027, 4, 1), fecha_fin=date(2027, 8, 31)
        )
        self.jornada = Jornada.objects.create(nombre="Matutina", hora_inicio=time(7, 0), hora_fin=time(13, 0))

        tipo_t = TipoUso.objects.get(nombre="Teoría")
        aula = Recurso.objects.create(campus=self.campus, codigo="A-101", capacidad=35)
        aula.tipos_uso.add(tipo_t)

        doc = Docente.objects.create(
            departamento=self.dep, cedula="0910000099", nombres="Carlos Ruiz",
            email="cruiz@uees.edu.ec", tipo_contrato="Tiempo completo", carga_maxima=20,
        )
        doc.campus.add(self.campus)

        # Curso de 4 horas de teoría en un solo día (Lunes 07:00-11:00)
        curso = Curso.objects.create(codigo="ISW401", nombre="Arquitectura", creditos=4, horas_teoria=4)
        DocenteCurso.objects.create(docente=doc, curso=curso)
        DisponibilidadDocente.objects.create(
            docente=doc, periodo=self.periodo, dia_semana=1, hora_inicio=time(7, 0), hora_fin=time(11, 0)
        )
        dem = Demanda.objects.create(
            periodo=self.periodo, curso=curso, carrera=self.carrera,
            jornada=self.jornada, campus=self.campus, num_paralelos=1, cupo=25,
        )
        Paralelo.objects.create(demanda=dem, codigo="P01", cupo=25)

    def test_activar_desactivar_regla_sin_codigo_y_aplicacion_en_siguiente_generacion(self):
        """Verifica Criterios 1 y 2 de HU16 (RF17): toggle web de regla y efecto inmediato en siguiente corrida."""
        from .motor.generador import generar_propuesta_horario

        self.client.force_login(self.user)

        # 1. El coordinador crea desde la vista web /horarios/reglas/ una restricción específica de carrera:
        #    MAX_HORAS_CONTINUAS = 2 (activa=True). Como el docente solo tiene 1 día de 4h y no tiene otro día
        #    para el segundo bloque de 2h, la generación v1 NO puede asignar el paralelo.
        resp_create = self.client.post(
            "/horarios/reglas/",
            {
                "codigo": "MAX_HORAS_CONTINUAS",
                "nombre": "Máximo 2h continuas Software",
                "tipo": "RESTRICCION",
                "periodo": "",
                "carrera": self.carrera.id,
                "tipo_valor": "ENTERO",
                "valor": "2",
                "unidad": "horas académicas",
                "descripcion": "Política interna de carrera",
                "activa": "on",
            },
        )
        self.assertEqual(resp_create.status_code, 302)
        regla_carrera = ReglaAsignacion.objects.get(codigo="MAX_HORAS_CONTINUAS", carrera=self.carrera)
        self.assertTrue(regla_carrera.activa)

        res_v1 = generar_propuesta_horario(periodo=self.periodo, carrera=self.carrera)
        self.assertEqual(res_v1.horario.version, 1)
        self.assertEqual(res_v1.paralelos_asignados, 0)

        # 2. El coordinador desactiva esa regla desde la interfaz web (/horarios/reglas/<id>/toggle/) sin tocar código
        resp_toggle = self.client.post(reverse("horarios:regla_toggle", args=[regla_carrera.pk]), {"activa": "0"})
        self.assertEqual(resp_toggle.status_code, 302)
        regla_carrera.refresh_from_db()
        self.assertFalse(regla_carrera.activa)

        # 3. En la siguiente generación (v2), aplica la regla general (4h continuas) y el paralelo SÍ se asigna (100%)
        res_v2 = generar_propuesta_horario(periodo=self.periodo, carrera=self.carrera)
        self.assertEqual(res_v2.horario.version, 2)
        self.assertEqual(res_v2.paralelos_asignados, 1)
        self.assertEqual(res_v2.porcentaje_asignacion, 100.0)

    def test_rechaza_tipos_y_rangos_invalidos_en_las_tres_reglas_del_motor(self):
        self.client.force_login(self.user)
        url = reverse("horarios:reglas_index")
        for codigo, tipo, valor in (
            ("MAX_HORAS_CONTINUAS", "TEXTO", "cuatro"),
            ("MAX_HORAS_CONTINUAS", "ENTERO", "0"),
            ("PAUSA_MINIMA", "ENTERO", "-1"),
            ("DURACION_HORA_ACADEMICA", "ENTERO", "0"),
        ):
            with self.subTest(codigo=codigo, tipo=tipo, valor=valor):
                respuesta = self.client.post(url, {
                    "codigo": codigo, "nombre": codigo, "tipo": "RESTRICCION",
                    "carrera": self.carrera.pk, "tipo_valor": tipo, "valor": valor, "activa": "on",
                })
                self.assertEqual(respuesta.status_code, 200)
                self.assertTrue(respuesta.context["form"].errors)
                self.assertFalse(ReglaAsignacion.objects.filter(codigo=codigo, carrera=self.carrera).exists())

    def test_ignora_una_regla_activa_invalida_y_no_permite_reactivarla(self):
        from .motor.generador import generar_propuesta_horario

        regla = ReglaAsignacion.objects.create(
            codigo="DURACION_HORA_ACADEMICA", nombre="Anterior", tipo="RESTRICCION",
            carrera=self.carrera, tipo_valor="TEXTO", valor="cuarenta y cinco",
        )
        with self.assertLogs("horarios.motor.reglas", level="WARNING"):
            resultado = generar_propuesta_horario(periodo=self.periodo, carrera=self.carrera)
        self.assertEqual(resultado.paralelos_asignados, 1)
        self.client.force_login(self.user)
        url = reverse("horarios:regla_toggle", args=[regla.pk])
        self.client.post(url, {"activa": "0"})
        self.client.post(url, {"activa": "1"}, follow=True)
        regla.refresh_from_db()
        self.assertFalse(regla.activa)

    def test_la_pantalla_y_los_cambios_requieren_coordinacion_o_administracion(self):
        from django.contrib.auth.models import Group, User

        self.client.force_login(self.user)
        self.assertEqual(self.client.get(reverse("horarios:reglas_index")).status_code, 200)
        director = User.objects.create_user(username="director_hu16")
        director.groups.add(Group.objects.get(name="Director de carrera"))
        self.client.force_login(director)
        regla = ReglaAsignacion.objects.get(codigo="PAUSA_MINIMA")
        url = reverse("horarios:reglas_index")
        respuesta = self.client.get(url)
        self.assertEqual(respuesta.status_code, 200)
        self.assertNotContains(respuesta, "Crear regla de asignación")
        self.assertEqual(self.client.post(url).status_code, 403)
        cambio = self.client.post(reverse("horarios:regla_toggle", args=[regla.pk]), {"activa": "0"})
        self.assertEqual(cambio.status_code, 403)
        regla.refresh_from_db()
        self.assertTrue(regla.activa)
