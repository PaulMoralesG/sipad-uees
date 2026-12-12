from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("auditoria", "0003_accion_enviar_revision"),
    ]

    operations = [
        migrations.AlterField(
            model_name="auditoria",
            name="accion",
            field=models.CharField(
                choices=[
                    ("CREAR", "Crear"),
                    ("MODIFICAR", "Modificar"),
                    ("DESACTIVAR", "Desactivar"),
                    ("ELIMINAR", "Eliminar"),
                    ("ENVIAR_REVISION", "Enviar a revisión"),
                    ("APROBAR", "Aprobar"),
                    ("RECHAZAR", "Rechazar"),
                    ("PUBLICAR", "Publicar"),
                    ("NUEVA_VERSION", "Nueva versión"),
                ],
                max_length=20,
            ),
        ),
    ]
