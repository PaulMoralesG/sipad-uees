"""Pruebas de la plantilla base: menú lateral, mensajes y hoja de estilos (SIPAD-72)."""
from django.contrib.auth.models import Group, User
from django.test import TestCase
from django.urls import reverse

from academico.models import Departamento, Docente, Facultad, Institucion


class PlantillaBaseTests(TestCase):
    def setUp(self):
        grupo, _ = Group.objects.get_or_create(name="Administrador")
        self.usuario = User.objects.create_user("admin1", password="clave-segura-123", is_staff=True)
        self.usuario.groups.add(grupo)

    def test_login_sin_menu(self):
        respuesta = self.client.get(reverse("login"))
        self.assertEqual(respuesta.status_code, 200)
        self.assertNotContains(respuesta, 'class="app-menu"')
        self.assertContains(respuesta, "css/login.css")

    def test_menu_lateral_en_inicio(self):
        self.client.force_login(self.usuario)
        respuesta = self.client.get(reverse("inicio"))
        self.assertContains(respuesta, 'class="app-menu"')
        self.assertContains(respuesta, "Estructura institucional")
        self.assertContains(respuesta, "Planes y cursos")
        self.assertContains(respuesta, 'aria-controls="menu-principal" aria-expanded="false"')
        self.assertNotIn("Disponibilidad", [opcion["etiqueta"] for opcion in respuesta.context["menu_opciones"]])

    def test_opcion_activa_resaltada(self):
        self.client.force_login(self.usuario)
        respuesta = self.client.get(reverse("academico:estructura_index"))
        self.assertContains(respuesta, 'class="activo" aria-current="page">Estructura institucional')

    def test_estructura_muestra_pestanas_y_boton_nuevo(self):
        self.client.force_login(self.usuario)
        respuesta = self.client.get(reverse("academico:estructura_index"), {"tab": "carreras"})
        self.assertContains(respuesta, "Facultades")
        self.assertContains(respuesta, "Carreras")
        self.assertContains(respuesta, "Campus")
        self.assertContains(respuesta, "+ Nueva carrera")

    def test_tablas_de_estructura_accesibles_con_teclado(self):
        self.client.force_login(self.usuario)
        for pestana in ("campus", "facultades", "carreras"):
            respuesta = self.client.get(reverse("academico:estructura_index"), {"tab": pestana})
            self.assertContains(respuesta, f'role="region" aria-label="Tabla de {pestana}" tabindex="0"')

    def test_menu_ignora_modulos_que_aun_no_existen(self):
        from seguridad.context_processors import OPCIONES, _resolver

        self.assertIsNone(_resolver(["modulo_inexistente:index"]))
        self.assertTrue(len(OPCIONES) >= 8)

    def test_menu_incluye_usuarios_y_roles(self):
        self.client.force_login(self.usuario)
        respuesta = self.client.get(reverse("inicio"))
        self.assertContains(respuesta, "Usuarios y roles")

    def test_menu_del_docente_oculta_opciones_sin_permiso(self):
        institucion = Institucion.objects.create(nombre="UEES")
        facultad = Facultad.objects.create(institucion=institucion, codigo="FING", nombre="Ingeniería")
        departamento = Departamento.objects.create(facultad=facultad, nombre="Computación")
        docente = User.objects.create_user("docente1", email="docente@example.com")
        docente.groups.add(Group.objects.get(name="Docente"))
        self.client.force_login(docente)

        respuesta = self.client.get(reverse("inicio"))
        self.assertEqual([opcion["etiqueta"] for opcion in respuesta.context["menu_opciones"]], ["Inicio", "Mi horario"])

        Docente.objects.create(
            departamento=departamento, cedula="0911111111", nombres="Docente de prueba",
            email=docente.email, tipo_contrato="Tiempo completo", carga_maxima=20,
        )
        respuesta = self.client.get(reverse("inicio"))
        etiquetas = [opcion["etiqueta"] for opcion in respuesta.context["menu_opciones"]]
        self.assertEqual(etiquetas, ["Inicio", "Disponibilidad", "Mi horario"])

    def test_tabla_de_facultades_tiene_las_mismas_columnas_que_celdas(self):
        institucion = Institucion.objects.create(nombre="UEES")
        Facultad.objects.create(institucion=institucion, codigo="FING", nombre="Ingeniería")
        self.client.force_login(self.usuario)
        html = self.client.get(reverse("academico:estructura_index"), {"tab": "facultades"}).content.decode()
        cuerpo = html.split("<tbody>")[1].split("</tbody>")[0]
        self.assertEqual(html.count('<th scope="col"'), cuerpo.count("<td"))


class MenuOpcionActivaTests(TestCase):
    """Solo la opción más específica queda resaltada (SIPAD-155)."""

    def setUp(self):
        self.usuario = User.objects.create_user("admin155", password="clave-segura-123")
        self.usuario.groups.add(Group.objects.get(name="Administrador"))
        self.client.force_login(self.usuario)

    def activas(self, url):
        respuesta = self.client.get(url)
        self.assertEqual(respuesta.status_code, 200)
        return [opcion["etiqueta"] for opcion in respuesta.context["menu_opciones"] if opcion["activa"]]

    def test_reglas_de_asignacion_no_resalta_horarios(self):
        self.assertEqual(self.activas(reverse("horarios:reglas_index")), ["Reglas de asignación"])
        respuesta = self.client.get(reverse("horarios:reglas_index"))
        self.assertContains(respuesta, 'aria-current="page"', count=1)

    def test_cada_pantalla_bajo_horarios_resalta_una_sola_opcion(self):
        casos = {
            reverse("horarios:index"): ["Horarios"],
            reverse("horarios:generar"): ["Horarios"],
            reverse("horarios:aprobacion_lista"): ["Por aprobar"],
            reverse("horarios:mi_horario"): ["Mi horario"],
        }
        for url, esperado in casos.items():
            with self.subTest(url=url):
                self.assertEqual(self.activas(url), esperado)

    def test_inicio_solo_se_resalta_en_la_raiz(self):
        self.assertEqual(self.activas(reverse("inicio")), ["Inicio"])
        self.assertEqual(self.activas(reverse("usuarios")), ["Usuarios y roles"])

    def test_url_activa_elige_la_coincidencia_mas_larga(self):
        from seguridad.context_processors import url_activa

        urls = ["/", "/horarios/", "/horarios/reglas/", None]
        self.assertEqual(url_activa("/horarios/reglas/3/editar/", urls), "/horarios/reglas/")
        self.assertEqual(url_activa("/horarios/7/ajuste/", urls), "/horarios/")
        self.assertEqual(url_activa("/", urls), "/")
        self.assertIsNone(url_activa("/otra/", urls))
