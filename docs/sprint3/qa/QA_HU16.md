# Verificación de reglas de asignación HU16

**Tarea:** [SIPAD-105](https://sipad-uees.atlassian.net/browse/SIPAD-105) · **Historia:** [SIPAD-36](https://sipad-uees.atlassian.net/browse/SIPAD-36) · **Fecha:** 22/11/2026

**Base revisada:** [`79e9ad6` en develop](https://github.com/PaulMoralesG/sipad-uees/commit/79e9ad6) · **Entorno:** Django 5.2.19, SQLite en memoria, migraciones desde una base vacía.

Se verificaron el modelo `ReglaAsignacion`, su carga inicial y el comportamiento por ORM. Los criterios de aceptación de HU16 se completan cuando Coordinación pueda activar o desactivar reglas desde la pantalla y el motor use los cambios en la siguiente generación. El [PR #57](https://github.com/PaulMoralesG/sipad-uees/pull/57) aporta los prototipos web y móvil, por lo que sirve de referencia para esa prueba.

## Resultados de la línea disponible

| Caso | Pasos y datos | Resultado observado | Estado |
|---|---|---|---|
| HU16-01 · Carga inicial | Migrar una base vacía. Consultar las reglas con período y carrera nulos y verificar valores, unidad y estado. | Tres reglas globales activas. Máximo continuo: 4 horas académicas. Pausa mínima: 15 minutos. Duración de la hora académica: 60 minutos. | Aprobado en SQLite |
| HU16-02 · Unicidad por alcance | Guardar el mismo código en ámbitos global, período sin carrera, carrera sin período, y período con carrera. Repetir cada combinación. Probar además el mismo código en otro período u otra carrera. | Los cuatro duplicados exactos fueron rechazados por la base, incluidos los dos casos con carrera nula. Las siete combinaciones distintas quedaron persistidas. | Aprobado en SQLite |
| HU16-03 · Tipos válidos | Validar con `full_clean()`, guardar y leer un entero, los dos booleanos, un texto y dos listas JSON, incluida la lista vacía. | Las seis entradas persistieron y `valor_tipado` devolvió los tipos y valores esperados. | Aprobado en SQLite |
| HU16-04 · Tipos inválidos | Validar `4.5` y `cuatro` como enteros, `sí` como booleano, y JSON incompleto y un objeto JSON como listas. | Las cinco entradas generaron error de validación en `valor`. La base conservó cero registros con esos valores de prueba. | Aprobado en validación del modelo |
| HU16-05 · Cambios persistidos | Desactivar `PAUSA_MINIMA`, cambiar el valor a 20, recargar y volver a activar la regla. | Se conservaron el valor y los estados tras leer de nuevo desde la base. | Aprobado por ORM |
| HU16-06 · Repetición de migraciones | Con los registros de control y la regla modificada, ejecutar `migrate` otra vez. Comparar IDs y el valor de pausa. | Se conservaron el conjunto de IDs y el valor de control, sin duplicados. | Aprobado en SQLite |

**Ejecución:** 14 de 14 pruebas automáticas de Django, incluidas las 5 pruebas existentes de reglas. `manage.py check` sin incidencias y `makemigrations --check --dry-run` sin cambios. Las seis comprobaciones anteriores se ejecutaron adicionalmente en SQLite en memoria con datos sintéticos. La [evidencia de cierre del Sprint 2](../../sprint2/qa/evidencia_pruebas_cierre_sprint2.md) documenta una ejecución anterior de 14 pruebas sobre PostgreSQL 16.15, con otra referencia de `develop`. En esta ejecución PostgreSQL no estuvo disponible porque el entorno no pudo acceder al servicio local de Docker. No se usó la base compartida.

Para repetir la suite, ejecutar desde `src` con una configuración de pruebas aislada:

```bash
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test --verbosity 2
```

La validación de los tipos ejercita `full_clean()`. La API debe rechazar los valores inválidos en el flujo de edición antes de persistirlos. La conversión de tipos tampoco sustituye la validación de límites de negocio acordados para cada código.

## Verificaciones pendientes

| Caso | Prueba y resultado esperado | Dependencia y estado |
|---|---|---|
| HU16-07 · Pantalla y permisos | Con un perfil de Coordinación autorizado, listar las reglas, editar las tres reglas base, desactivar y reactivar, guardar y recargar. Comprobar que un perfil sin autorización no puede guardar cambios. Capturar resultado por rol y evidencia de persistencia. | [SIPAD-99](https://sipad-uees.atlassian.net/browse/SIPAD-99) y [SIPAD-135](https://sipad-uees.atlassian.net/browse/SIPAD-135). Pendiente. |
| HU16-08 · Validación del flujo de edición | Repetir desde la interfaz y la API los casos de los cuatro tipos. Los datos válidos se guardan y los inválidos muestran un error de campo, preservan el valor anterior y permiten corregir la entrada. | [SIPAD-99](https://sipad-uees.atlassian.net/browse/SIPAD-99) y [SIPAD-135](https://sipad-uees.atlassian.net/browse/SIPAD-135). Pendiente. |
| HU16-09 · Vigencia en la siguiente generación | Generar con una regla global, aplicar una regla por período con valor distinto y generar de nuevo. Desactivarla y contrastar el retorno a la regla aplicable. Verificar precedencia entre período y carrera con el criterio definitivo del PO y comprobar que una propuesta anterior no cambie retrospectivamente. | [SIPAD-91](https://sipad-uees.atlassian.net/browse/SIPAD-91), [SIPAD-100](https://sipad-uees.atlassian.net/browse/SIPAD-100) y [SIPAD-135](https://sipad-uees.atlassian.net/browse/SIPAD-135). Pendiente. |
| HU16-10 · Persistencia en PostgreSQL | Repetir HU16-01, HU16-02 y HU16-06 sobre PostgreSQL 16 aislado y registrar la versión, el SHA y las restricciones verificadas. | Entorno PostgreSQL 16 de QA. Pendiente para este corte. |

**Veredicto:** conformidad parcial para modelo, migraciones, unicidad, validación de tipos y persistencia en SQLite. La aceptación funcional de HU16 y la repetición de esta evidencia en PostgreSQL siguen abiertas.
