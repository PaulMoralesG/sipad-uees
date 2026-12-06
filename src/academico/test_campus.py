from django.test import TestCase
from django.urls import reverse

from . import models
from .test_catalogo_base import CatalogoBase


class CampusYCursosHU06Tests(CatalogoBase, TestCase):
    def test_un_docente_puede_tener_varios_campus_y_cursos(self):
        docente = models.Docente.objects.create(
            departamento=self.departamento, cedula="0912345678", nombres="María Torres",
            email="mtorres@uees.edu.ec", tipo_contrato="Tiempo completo", carga_maxima=20,
        )
        self.client.post(reverse("academico:docente_campus", args=[docente.pk]), {
            "campus": [self.campus_a.pk, self.campus_b.pk],
            "cursos": [self.curso_a.pk, self.curso_b.pk],
        })
        docente.refresh_from_db()
        self.assertEqual(docente.campus.count(), 2)
        self.assertEqual(docente.cursos.count(), 2)
