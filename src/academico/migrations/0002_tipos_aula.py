from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("academico", "0001_initial")]
    operations = [
        migrations.AddField(
            model_name="curso",
            name="tipos_aula",
            field=models.ManyToManyField(
                blank=True,
                help_text="Tipos de aula alternativos para el curso, sin horas por tipo (SIPAD-52).",
                related_name="cursos",
                to="academico.tipouso",
            ),
        ),
    ]
