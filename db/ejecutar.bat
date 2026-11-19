@echo off

echo Paso: Generar tablas internas de Django (sesiones, admin, contenttypes)
python ..\src\manage.py migrate

pause