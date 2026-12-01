import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("academico", "0004_codigos_estructura")]
    operations = [
        migrations.CreateModel(
            name="Franja",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("hora_inicio", models.TimeField()),
                ("hora_fin", models.TimeField()),
                ("jornada", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="franjas", to="academico.jornada")),
            ],
            options={"verbose_name": "franja", "verbose_name_plural": "franjas", "ordering": ["hora_inicio", "hora_fin"]},
        ),
    ]
