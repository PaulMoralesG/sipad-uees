#!/usr/bin/env bash
# Construcción en Render: dependencias, estáticos y migraciones.
set -o errexit
pip install -r requirements.txt
python manage.py collectstatic --no-input
python manage.py migrate --no-input
# Proyecto de simulacion: datos de ejemplo en cada despliegue (el comando es repetible, no duplica).
python manage.py cargar_datos_demo
python manage.py preparar_demo_ajuste

# Administrador inicial: no sobrescribe cuentas y detiene el build si falla.
python manage.py asegurar_admin_render
