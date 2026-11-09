# Sprint 2 · Entrega de modelos (SIPAD-46)

**Alejandro Salgado · 09/11/2026.** Revisión para el examen del 14/11 y para los scripts SIPAD-50. La implementación de referencia es `develop` en `2b4179a`.

- [Revisión, diferencias con SQL y recomendaciones](revision_modelos_SIPAD-46.md).
- [Clases UML editable: nueve páginas](diagrama_clases.drawio) · [índice visual PNG](diagrama_clases.png).
- [E-R Django editable: ocho páginas](diagrama_entidad_relacion.drawio) · [índice visual PNG](diagrama_entidad_relacion.png).
- [Inventario de 26 tablas seleccionadas, campos y relaciones](modelo_django.json).

## Vistas para el documento

Las vistas parciales son partes del mismo modelo. Una caja gris referencia una clase descrita por completo en otra vista. Abrir cada PNG/SVG individual permite leerlo al tamaño original; los índices visuales no sustituyen las figuras detalladas del documento.

| Vista / paquete | Clases UML | E-R de Django |
|---|---|---|
| 01 · Estructura institucional | [PNG](diagramas/clases_01_estructura.png) · [SVG](diagramas/clases_01_estructura.svg) | [PNG](diagramas/er_01_estructura.png) · [SVG](diagramas/er_01_estructura.svg) |
| 02 · Planes y cursos | [PNG](diagramas/clases_02_oferta.png) · [SVG](diagramas/clases_02_oferta.svg) | [PNG](diagramas/er_02_oferta.png) · [SVG](diagramas/er_02_oferta.svg) |
| 03 · Docentes y carga | [PNG](diagramas/clases_03_docentes.png) · [SVG](diagramas/clases_03_docentes.svg) | [PNG](diagramas/er_03_docentes.png) · [SVG](diagramas/er_03_docentes.svg) |
| 04 · Recursos físicos | [PNG](diagramas/clases_04_recursos.png) · [SVG](diagramas/clases_04_recursos.svg) | [PNG](diagramas/er_04_recursos.png) · [SVG](diagramas/er_04_recursos.svg) |
| 05 · Disponibilidad | [PNG](diagramas/clases_05_disponibilidad.png) · [SVG](diagramas/clases_05_disponibilidad.svg) | [PNG](diagramas/er_05_disponibilidad.png) · [SVG](diagramas/er_05_disponibilidad.svg) |
| 06 · Demanda, períodos y jornadas | [PNG](diagramas/clases_06_demanda.png) · [SVG](diagramas/clases_06_demanda.svg) | [PNG](diagramas/er_06_demanda.png) · [SVG](diagramas/er_06_demanda.svg) |
| 07 · Horarios | [PNG](diagramas/clases_07_horarios.png) · [SVG](diagramas/clases_07_horarios.svg) | [PNG](diagramas/er_07_horarios.png) · [SVG](diagramas/er_07_horarios.svg) |
| 08 · Seguridad y auditoría | [PNG](diagramas/clases_08_seguridad.png) · [SVG](diagramas/clases_08_seguridad.svg) | [PNG](diagramas/er_08_seguridad.png) · [SVG](diagramas/er_08_seguridad.svg) |
| 09 · Roles y motor, diseño propuesto | [PNG](diagramas/clases_09_diseno.png) · [SVG](diagramas/clases_09_diseno.svg) | No crea tablas |

Los tipos de campo del E-R son tipos Django. El alcance excluye tablas internas de permisos, sesiones y logs del administrador. La vista UML 09 representa diseño propuesto, claramente separado de las clases implementadas.

## Edición y regeneración

Abrir el `.drawio` en diagrams.net; elegir la página del módulo en las pestañas inferiores. Las clases, atributos y conectores son elementos editables, no una imagen pegada.

Para regenerar desde código, instalar las dependencias Python del proyecto, ejecutar `exportar_modelos.py`, y ejecutar `npm ci` seguido de `npm run diagramas` en esta carpeta. Ver los comandos completos y la leyenda UML en la [revisión](revision_modelos_SIPAD-46.md#validación-reproducible). Las ediciones manuales al `.drawio` no se reimportan al generador: actualizar la fuente antes de regenerar para conservarlas.
