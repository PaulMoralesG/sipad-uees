import datetime

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group

from . import models


class CatalogoBase:
    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user(username="coord.catalogo", password="Clave.Segura123")
        cls.user.groups.add(Group.objects.get(name="Coordinador académico"))
        institucion = models.Institucion.objects.create(nombre="UEES")
        facultad = models.Facultad.objects.create(institucion=institucion, codigo="FING", nombre="Ingeniería")
        cls.departamento = models.Departamento.objects.create(facultad=facultad, nombre="Computación")
        cls.campus_a = models.Campus.objects.create(institucion=institucion, nombre="Samborondón")
        cls.campus_b = models.Campus.objects.create(institucion=institucion, nombre="Quito")
        cls.curso_a = models.Curso.objects.create(codigo="ISW201", nombre="Software II", creditos=4, horas_teoria=2)
        cls.curso_b = models.Curso.objects.create(codigo="BDD201", nombre="Bases II", creditos=4, horas_teoria=2)
        cls.periodo = models.PeriodoAcademico.objects.create(
            codigo="2027-1",
            fecha_inicio=datetime.date(2027, 4, 5),
            fecha_fin=datetime.date(2027, 8, 20),
        )

    def setUp(self):
        self.client.force_login(self.user)
