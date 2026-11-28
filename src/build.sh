#!/usr/bin/env bash
# Construcción en Render: dependencias, estáticos y migraciones.
set -o errexit
pip install -r requirements.txt
python manage.py collectstatic --no-input
python manage.py migrate --no-input
# Proyecto de simulacion: datos de ejemplo en cada despliegue (el comando es repetible, no duplica).
python manage.py cargar_datos_demo

# Administrador inicial: solo si las variables existen en Render (no se guardan en el repo).
if [[ -n "${DJANGO_SUPERUSER_USERNAME:-}" && -n "${DJANGO_SUPERUSER_PASSWORD:-}" ]]; then
  python manage.py createsuperuser --no-input || true
fi
