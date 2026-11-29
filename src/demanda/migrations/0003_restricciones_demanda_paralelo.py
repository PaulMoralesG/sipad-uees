from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("demanda", "0002_consolidar_demanda"),
    ]

    operations = [
        migrations.AlterModelOptions(
            name="demanda",
            options={
                "ordering": ["-periodo__fecha_inicio", "carrera__codigo", "curso__codigo"],
                "verbose_name": "demanda académica",
                "verbose_name_plural": "demandas académicas",
            },
        ),
        migrations.AlterModelOptions(
            name="paralelo",
            options={
                "ordering": ["codigo"],
                "verbose_name": "paralelo",
                "verbose_name_plural": "paralelos",
            },
        ),
        migrations.AddConstraint(
            model_name="demanda",
            constraint=models.UniqueConstraint(
                fields=("periodo", "curso", "carrera", "jornada", "campus"),
                name="uq_demanda_periodo_curso_carrera_jornada_campus",
            ),
        ),
        migrations.AddConstraint(
            model_name="paralelo",
            constraint=models.UniqueConstraint(
                fields=("demanda", "codigo"),
                name="uq_paralelo_demanda_codigo",
            ),
        ),
    ]
