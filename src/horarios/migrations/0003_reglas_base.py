"""Carga las reglas base confirmadas por el PO (Edwin) el 17/11/2026 (SIPAD-51).

Es repetible: si la regla general ya existe, no la modifica, así que respeta los
cambios que alguien haya hecho después desde el administrador.

"""
from django.db import migrations

REGLAS_BASE = [
    {
        "codigo": "MAX_HORAS_CONTINUAS",
        "nombre": "Máximo de horas académicas continuas por docente",
        "tipo": "RESTRICCION",
        "tipo_valor": "ENTERO",
        "valor": "4",
        "unidad": "horas académicas",
        "descripcion": "Regla donde se especifica el valor del máximo de horas continuas",
    },
    {
        "codigo": "PAUSA_MINIMA",
        "nombre": "Pausa mínima entre bloques continuos",
        "tipo": "RESTRICCION",
        "tipo_valor": "ENTERO",
        "valor": "15",
        "unidad": "minutos",
        "descripcion": "Regla donde se especifica el valor de la pausa mínima en minutos",
    },
    {
        "codigo": "DURACION_HORA_ACADEMICA",
        "nombre": "Duración de hora académica",
        "tipo": "RESTRICCION",
        "tipo_valor": "ENTERO",
        "valor": "60",
        "unidad": "minutos",
        "descripcion": "Regla donde se especifica el valor de la duración de hora académica continuas por docente",
    }    
]


def cargar_reglas(apps, schema_editor):
    Regla = apps.get_model("horarios", "ReglaAsignacion")
    for datos in REGLAS_BASE:
        Regla.objects.get_or_create(
            codigo=datos["codigo"], periodo=None, carrera=None, defaults=datos
        )


def quitar_reglas(apps, schema_editor):
    Regla = apps.get_model("horarios", "ReglaAsignacion")
    Regla.objects.filter(
        codigo__in=[r["codigo"] for r in REGLAS_BASE], periodo=None, carrera=None
    ).delete()


class Migration(migrations.Migration):
    dependencies = [("horarios", "0002_regla_asignacion")]
    operations = [migrations.RunPython(cargar_reglas, quitar_reglas)]
