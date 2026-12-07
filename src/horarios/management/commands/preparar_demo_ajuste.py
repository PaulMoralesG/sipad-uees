"""Prepara la demostración del ajuste de horario: python manage.py preparar_demo_ajuste"""
from django.core.management.base import BaseCommand

from horarios.demo_ajuste import preparar_demo_ajuste


class Command(BaseCommand):
    help = (
        "Crea el catálogo DEMO, separado de los datos reales, y deja en cada carrera "
        "de demostración un horario en Borrador con bloques y cero choques."
    )

    def handle(self, *args, **options):
        for carrera, periodo, estado in preparar_demo_ajuste():
            self.stdout.write(f"{carrera} ({periodo}): {estado}")
        self.stdout.write(self.style.SUCCESS("Demostración del ajuste de horario lista."))
