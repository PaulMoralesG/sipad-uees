from itertools import groupby
from operator import attrgetter

from django.db import migrations


def consolidar_demanda(apps, schema_editor):
    Demanda = apps.get_model("demanda", "Demanda")
    Paralelo = apps.get_model("demanda", "Paralelo")
    db = schema_editor.connection.alias
    demandas = Demanda.objects.using(db)
    paralelos = Paralelo.objects.using(db)
    campos = ("periodo_id", "curso_id", "carrera_id", "jornada_id", "campus_id")

    for _, grupo in groupby(list(demandas.order_by(*campos, "pk")), attrgetter(*campos)):
        principal, *duplicadas = grupo
        originales = [principal, *duplicadas]
        ids = [demanda.pk for demanda in originales]
        existentes = list(paralelos.filter(demanda_id__in=ids).order_by("demanda_id", "pk"))
        reservados = {paralelo.codigo for paralelo in existentes}
        usados = set()
        siguiente = 1

        def codigo_disponible():
            nonlocal siguiente
            while f"P{siguiente:02d}" in reservados:
                siguiente += 1
            codigo = f"P{siguiente:02d}"
            reservados.add(codigo)
            return codigo

        cantidades = {}
        for paralelo in existentes:
            cantidades[paralelo.demanda_id] = cantidades.get(paralelo.demanda_id, 0) + 1
            codigo_anterior = paralelo.codigo
            if codigo_anterior in usados:
                paralelo.codigo = codigo_disponible()
            usados.add(paralelo.codigo)
            if paralelo.demanda_id != principal.pk or paralelo.codigo != codigo_anterior:
                paralelos.filter(pk=paralelo.pk).update(demanda_id=principal.pk, codigo=paralelo.codigo)

        if duplicadas:
            faltantes = [
                Paralelo(demanda_id=principal.pk, codigo=codigo_disponible(), cupo=demanda.cupo)
                for demanda in originales
                for _ in range(max(0, demanda.num_paralelos - cantidades.get(demanda.pk, 0)))
            ]
            paralelos.bulk_create(faltantes)
            demandas.filter(pk=principal.pk).update(num_paralelos=len(existentes) + len(faltantes))
            demandas.filter(pk__in=[demanda.pk for demanda in duplicadas]).delete()


class Migration(migrations.Migration):
    dependencies = [("demanda", "0001_initial")]

    operations = [migrations.RunPython(consolidar_demanda)]
