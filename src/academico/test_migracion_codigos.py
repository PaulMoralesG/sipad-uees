from django.db import connection
from django.db.migrations.executor import MigrationExecutor
from django.test import TransactionTestCase


class MigracionCodigosEstructuraTests(TransactionTestCase):
    def test_asigna_codigos_y_resuelve_colisiones_sin_perder_relaciones(self):
        anterior = [("academico", "0003_oferta_planes_cursos")]
        ejecutor = MigrationExecutor(connection)
        destino = ejecutor.loader.graph.leaf_nodes()
        self.addCleanup(lambda: MigrationExecutor(connection).migrate(destino))
        ejecutor.migrate(anterior)
        modelos = ejecutor.loader.project_state(anterior).apps
        institucion = modelos.get_model("academico", "Institucion").objects.create(nombre="Migración QA")
        Campus = modelos.get_model("academico", "Campus")
        sede_a = Campus.objects.create(institucion=institucion, nombre="Sede A", ciudad="Guayaquil")
        sede_b = Campus.objects.create(institucion=institucion, nombre="Sede B", ciudad="Quito")
        Facultad = modelos.get_model("academico", "Facultad")
        fac_a = Facultad.objects.create(institucion=institucion, codigo="FING", nombre="Facultad A")
        fac_b = Facultad.objects.create(institucion=institucion, codigo="fing", nombre="Facultad B")
        Carrera = modelos.get_model("academico", "Carrera")
        car_a = Carrera.objects.create(facultad=fac_a, codigo="ISW", nombre="Carrera A")
        car_b = Carrera.objects.create(facultad=fac_b, codigo="isw", nombre="Carrera B")
        plan = modelos.get_model("academico", "PlanEstudio").objects.create(
            carrera=car_b, codigo="P01", anio_vigencia=2026,
        )

        ejecutor = MigrationExecutor(connection)
        ejecutor.migrate(destino)
        modelos = ejecutor.loader.project_state(destino).apps
        Campus = modelos.get_model("academico", "Campus")
        migrada_a = Campus.objects.get(pk=sede_a.pk)
        migrada_b = Campus.objects.get(pk=sede_b.pk)
        self.assertNotEqual(migrada_a.codigo, migrada_b.codigo)
        self.assertEqual((migrada_a.ciudad, migrada_b.ciudad), ("Guayaquil", "Quito"))
        Facultad = modelos.get_model("academico", "Facultad")
        self.assertEqual(Facultad.objects.get(pk=fac_a.pk).codigo, "FING")
        self.assertNotEqual(Facultad.objects.get(pk=fac_b.pk).codigo.lower(), "fing")
        Carrera = modelos.get_model("academico", "Carrera")
        self.assertEqual(Carrera.objects.get(pk=car_a.pk).codigo, "ISW")
        migrada = Carrera.objects.get(pk=car_b.pk)
        self.assertNotEqual(migrada.codigo.lower(), "isw")
        self.assertEqual(migrada.facultad_id, fac_b.pk)
        self.assertEqual(modelos.get_model("academico", "PlanEstudio").objects.get(pk=plan.pk).carrera_id, car_b.pk)
