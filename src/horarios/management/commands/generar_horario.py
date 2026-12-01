"""Comando de gestión para ejecutar el motor de horarios desde consola (HU10 / SIPAD-32)."""
from django.core.management.base import BaseCommand, CommandError

from academico.models import Carrera, PeriodoAcademico
from horarios.motor.generador import generar_propuesta_horario


class Command(BaseCommand):
    help = "Genera una propuesta de horario en estado Borrador para un período y carrera (HU10 / SIPAD-32)."

    def add_arguments(self, parser):
        parser.add_argument("--periodo", required=True, help="Código del período académico (ej. QA-2027-1)")
        parser.add_argument("--carrera", required=True, help="Código de la carrera (ej. QA92-SW)")
        parser.add_argument("--observacion", default="", help="Observación opcional para la versión generada")

    def handle(self, *args, **options):
        try:
            periodo = PeriodoAcademico.objects.get(codigo=options["periodo"])
        except PeriodoAcademico.DoesNotExist as exc:
            raise CommandError(f"No existe el período '{options['periodo']}'.") from exc

        try:
            carrera = Carrera.objects.get(codigo=options["carrera"])
        except Carrera.DoesNotExist as exc:
            raise CommandError(f"No existe la carrera '{options['carrera']}'.") from exc

        resultado = generar_propuesta_horario(
            periodo=periodo,
            carrera=carrera,
            observacion=options["observacion"],
        )

        self.stdout.write(self.style.SUCCESS(
            f"Horario creado: {resultado.horario} | Estado: {resultado.horario.estado} | "
            f"Cobertura: {resultado.paralelos_asignados}/{resultado.total_paralelos} "
            f"({resultado.porcentaje_asignacion:.2f}%) | Bloques: {resultado.asignaciones_creadas}"
        ))
        if resultado.no_asignados:
            self.stdout.write(self.style.WARNING("Paralelos no asignados:"))
            for item in resultado.no_asignados:
                self.stdout.write(
                    f"  - {item.curso_codigo}-{item.paralelo_codigo} (cupo {item.cupo}): {item.causa}"
                )
