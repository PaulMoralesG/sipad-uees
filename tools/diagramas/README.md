# Herramientas de diagramas SIPAD-46

Los entregables están en docs/sprint2/. Esta carpeta contiene generador, dependencias, inventario Django, manifiesto y SVG de apoyo.

Desde src: `.venv\Scripts\python.exe ..\tools\diagramas\exportar_modelos.py`.
Desde tools/diagramas: `npm ci` y `npm run diagramas`.

El exportador inspecciona metadatos sin consultar ni modificar la BD. El generador escribe draw.io y PNG en docs/sprint2/, SVG en tools/diagramas/svg/ y manifest.json en esta carpeta.

Las operaciones de negocio de business se marcan {propuesto}: son diseño futuro, no métodos Python implementados. verbs alinea las asociaciones UML con la Figura 3 (docs/sprint1/modelo_dominio.png). El E-R conserva los nombres de FK.

La primera página UML muestra todas las clases y relaciones; las nueve páginas siguientes detallan atributos y métodos. Las cajas grises referencian la misma clase. La herencia de roles y el motor son diseño propuesto.

Los draw.io contienen elementos nativos editables. Las ediciones manuales no se reimportan: actualizar la fuente antes de regenerar. La misma fuente genera editable e imágenes.
