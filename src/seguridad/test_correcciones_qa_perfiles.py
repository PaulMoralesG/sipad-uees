"""Correcciones del QA integral por perfiles del 04/12/2026 (SIPAD-110).

Cubre las tarjetas de Inicio por perfil, el correo duplicado entre cuentas activas
y el diálogo de confirmación propio para eliminar o desactivar.
"""
from django.contrib.auth.models import Group, Permission, User
from django.test import TestCase
from django.urls import reverse

from academico.models import Departamento, Docente, Facultad, Institucion
from disponibilidad.services import obtener_docente_usuario


def _nombres(respuesta):
    return [nombre for nombre, *_ in respuesta.context["modulos"]]


class TarjetasDeInicioPorPerfilTests(TestCase):
    def _cuenta(self, nombre, *roles, **extra):
        usuario = User.objects.create_user(nombre, email=f"{nombre}@example.com", **extra)
        for rol in roles:
            usuario.groups.add(Group.objects.get(name=rol))
        self.client.force_login(usuario)
        return usuario

    def test_administrador_staff_ve_los_modulos_con_pantalla_y_la_auditoria(self):
        usuario = self._cuenta("admin1", "Administrador", is_staff=True)
        usuario.user_permissions.add(Permission.objects.get(
            content_type__app_label="auditoria", codename="view_auditoria",
        ))
        nombres = _nombres(self.client.get(reverse("inicio")))
        self.assertEqual(
            nombres,
            ["Datos académicos", "Demanda académica", "Horarios", "Auditoría"],
        )

    def test_staff_sin_permiso_de_auditoria_no_ve_la_tarjeta(self):
        self._cuenta("staff_sin_bitacora", "Administrador", is_staff=True)
        self.assertNotIn("Auditoría", _nombres(self.client.get(reverse("inicio"))))

    def test_coordinador_no_ve_auditoria_si_no_entra_al_sitio_de_administracion(self):
        self._cuenta("coord1", "Coordinador académico")
        nombres = _nombres(self.client.get(reverse("inicio")))
        self.assertIn("Horarios", nombres)
        self.assertNotIn("Auditoría", nombres)

    def test_director_solo_ve_demanda_y_horarios(self):
        self._cuenta("dir1", "Director de carrera")
        self.assertEqual(_nombres(self.client.get(reverse("inicio"))), ["Demanda académica", "Horarios"])

    def test_estudiante_no_ve_tarjetas_que_lo_devuelvan_al_ingreso(self):
        self._cuenta("est1", "Estudiante")
        respuesta = self.client.get(reverse("inicio"))
        self.assertEqual(_nombres(respuesta), [])
        self.assertNotContains(respuesta, "no tiene módulos habilitados")
        self.assertNotContains(respuesta, 'href="/horarios/"')

    def test_las_tarjetas_de_inicio_no_muestran_la_linea_de_responsable(self):
        self._cuenta("admin2", "Administrador", is_staff=True)
        respuesta = self.client.get(reverse("inicio"))
        self.assertTrue(_nombres(respuesta))
        self.assertNotContains(respuesta, "Responsable:")

    def test_cuenta_sin_rol_no_ve_modulos(self):
        self._cuenta("sinrol")
        respuesta = self.client.get(reverse("inicio"))
        self.assertEqual(_nombres(respuesta), [])
        self.assertContains(respuesta, "sin rol asignado")

    def test_docente_sin_ficha_no_ve_disponibilidad_y_con_ficha_si(self):
        usuario = self._cuenta("doc1", "Docente")
        self.assertEqual(_nombres(self.client.get(reverse("inicio"))), [])
        institucion = Institucion.objects.create(nombre="UEES")
        facultad = Facultad.objects.create(institucion=institucion, codigo="FING", nombre="Ingeniería")
        departamento = Departamento.objects.create(facultad=facultad, nombre="Computación")
        Docente.objects.create(
            departamento=departamento, cedula="0911111111", nombres="Docente de prueba",
            email=usuario.email, tipo_contrato="Tiempo completo", carga_maxima=20,
        )
        self.assertEqual(_nombres(self.client.get(reverse("inicio"))), ["Disponibilidad docente"])

    def test_con_varios_roles_se_muestra_la_union(self):
        self._cuenta("mixto", "Director de carrera", "Coordinador académico")
        nombres = _nombres(self.client.get(reverse("inicio")))
        self.assertEqual(nombres, ["Datos académicos", "Demanda académica", "Horarios"])

    def test_las_tarjetas_coinciden_con_el_menu_lateral(self):
        for roles in (("Administrador",), ("Coordinador académico",), ("Director de carrera",), ("Estudiante",), ()):
            usuario = self._cuenta(f"u{len(roles)}{''.join(r[0] for r in roles)}", *roles)
            respuesta = self.client.get(reverse("inicio"))
            menu = {opcion["url"] for opcion in respuesta.context["menu_opciones"]}
            for _, _, url, _ in respuesta.context["modulos"]:
                if url in ("/admin/auditoria/",):
                    continue
                self.assertTrue(any(m.startswith(url) for m in menu), (roles, url))
            usuario.delete()


class CorreoDuplicadoTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_user("admin.correo", email="admin@example.com")
        self.admin.groups.add(Group.objects.get(name="Administrador"))
        self.client.force_login(self.admin)
        self.docente = User.objects.create_user("docente.orig", email="Docente@Uees.edu.ec")
        self.docente.groups.add(Group.objects.get(name="Docente"))

    def _datos(self, **extra):
        datos = {
            "username": "nuevo", "first_name": "Nuevo", "last_name": "Usuario",
            "email": "docente@uees.edu.ec", "password": "Clave-segura-9271", "password2": "Clave-segura-9271",
            "is_active": "on",
        }
        datos.update(extra)
        return datos

    def test_alta_rechaza_correo_de_otra_cuenta_activa_sin_distinguir_mayusculas(self):
        respuesta = self.client.post(reverse("usuario_crear"), self._datos(email="DOCENTE@uees.edu.ec"))
        self.assertEqual(respuesta.status_code, 200)
        self.assertFormError(respuesta.context["form"], "email", "Ya existe otra cuenta activa con ese correo institucional.")
        self.assertFalse(User.objects.filter(username="nuevo").exists())

    def test_alta_permite_correo_de_una_cuenta_inactiva(self):
        self.docente.is_active = False
        self.docente.save()
        respuesta = self.client.post(reverse("usuario_crear"), self._datos())
        self.assertRedirects(respuesta, reverse("usuarios"))

    def test_edicion_rechaza_tomar_el_correo_de_otra_cuenta_activa(self):
        otro = User.objects.create_user("otro", email="otro@uees.edu.ec")
        respuesta = self.client.post(
            reverse("usuario_editar", args=[otro.pk]),
            self._datos(username="otro", email="docente@uees.edu.ec", password="", password2=""),
        )
        self.assertFormError(respuesta.context["form"], "email", "Ya existe otra cuenta activa con ese correo institucional.")
        otro.refresh_from_db()
        self.assertEqual(otro.email, "otro@uees.edu.ec")

    def test_edicion_conserva_el_propio_correo(self):
        respuesta = self.client.post(
            reverse("usuario_editar", args=[self.docente.pk]),
            self._datos(username="docente.orig", email="docente@uees.edu.ec", first_name="Ana", password="", password2=""),
        )
        self.assertRedirects(respuesta, reverse("usuarios"))

    def test_reactivar_con_correo_en_uso_se_rechaza(self):
        inactivo = User.objects.create_user("inactivo", email="docente@uees.edu.ec", is_active=False)
        respuesta = self.client.post(
            reverse("usuario_editar", args=[inactivo.pk]),
            self._datos(username="inactivo", password="", password2=""),
        )
        self.assertFormError(respuesta.context["form"], "email", "Ya existe otra cuenta activa con ese correo institucional.")
        inactivo.refresh_from_db()
        self.assertFalse(inactivo.is_active)

    def test_la_ficha_del_docente_conserva_el_acceso_tras_el_intento_duplicado(self):
        institucion = Institucion.objects.create(nombre="UEES")
        facultad = Facultad.objects.create(institucion=institucion, codigo="FING", nombre="Ingeniería")
        departamento = Departamento.objects.create(facultad=facultad, nombre="Computación")
        ficha = Docente.objects.create(
            departamento=departamento, cedula="0911111111", nombres="Docente Original",
            email="docente@uees.edu.ec", tipo_contrato="Tiempo completo", carga_maxima=20,
        )
        self.client.post(reverse("usuario_crear"), self._datos())
        self.assertEqual(obtener_docente_usuario(self.docente), ficha)


class DialogoDeConfirmacionTests(TestCase):
    def setUp(self):
        admin = User.objects.create_user("admin.dialogo", is_staff=True)
        admin.groups.add(Group.objects.get(name="Administrador"))
        self.client.force_login(admin)
        institucion = Institucion.objects.create(nombre="UEES")
        Facultad.objects.create(institucion=institucion, codigo="FING", nombre="Ingeniería")

    def test_el_script_define_el_dialogo_propio_y_la_hoja_de_estilos_lo_diseña(self):
        from pathlib import Path

        estaticos = Path(__file__).resolve().parent.parent / "static"
        script = (estaticos / "js" / "sipad.js").read_text(encoding="utf-8")
        estilos = (estaticos / "css" / "sipad.css").read_text(encoding="utf-8")
        self.assertIn('getAttribute("data-confirmar")', script)
        self.assertIn("dialogo-confirmar-aceptar", script)
        self.assertIn(".dialogo-confirmar", estilos)

    def test_eliminar_usa_data_confirmar_y_no_el_cuadro_nativo(self):
        respuesta = self.client.get(reverse("academico:estructura_index"), {"tab": "facultades"})
        self.assertContains(respuesta, 'data-confirmar="¿Eliminar la facultad?"')
        self.assertContains(respuesta, 'data-confirmar-boton="Eliminar"')
        self.assertNotContains(respuesta, "confirm(")
