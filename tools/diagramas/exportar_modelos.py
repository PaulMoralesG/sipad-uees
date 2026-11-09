r"""Extrae el modelo Django sin consultar ni modificar la base de datos.

Desde src: .venv\Scripts\python ../tools/diagramas/exportar_modelos.py
"""
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
import django
django.setup()
from django.apps import apps
from django.contrib.auth.models import User, Group

APP_LABELS = {"academico", "disponibilidad", "demanda", "horarios", "auditoria"}
models = [m for m in apps.get_models() if m._meta.app_label in APP_LABELS]
models += [User, Group, User.groups.through]
models += [field.remote_field.through for m in list(models) for field in m._meta.local_many_to_many
           if field.remote_field.through._meta.auto_created and m not in (User, Group)]
result = []
for model in models:
    fields = []
    for field in model._meta.local_fields:
        item = {"name": field.name, "column": field.column, "type": field.get_internal_type(),
                "null": field.null, "pk": field.primary_key, "unique": field.unique}
        if field.is_relation:
            item.update(target=field.related_model.__name__, on_delete=field.remote_field.on_delete.__name__)
        fields.append(item)
    result.append({"name": model.__name__, "app": model._meta.app_label,
                   "table": model._meta.db_table, "fields": fields,
                   "unique_together": list(model._meta.unique_together),
                   "methods": [n for n in ("__str__", "clean") if n in model.__dict__],
                   "auto_created": bool(model._meta.auto_created)})
output = Path(__file__).with_name("modelo_django.json")
output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"{len(result)} tablas extraídas a {output.name}")
