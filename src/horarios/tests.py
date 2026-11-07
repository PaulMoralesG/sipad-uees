import datetime as dt

from django.test import SimpleTestCase

from .motor import se_solapan

H = dt.time


class ChoquesTests(SimpleTestCase):
    def test_solapamiento_mismo_dia(self):
        self.assertTrue(se_solapan(1, H(8), H(10), 1, H(9), H(11)))

    def test_franjas_contiguas_no_chocan(self):
        self.assertFalse(se_solapan(1, H(8), H(9), 1, H(9), H(10)))

    def test_distinto_dia_no_choca(self):
        self.assertFalse(se_solapan(1, H(8), H(10), 2, H(8), H(10)))
