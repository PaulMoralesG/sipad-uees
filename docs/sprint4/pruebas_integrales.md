# Pruebas integrales del MVP de SIPAD

**Corte del 1 de diciembre de 2026 · En curso**

[SIPAD-110](https://sipad-uees.atlassian.net/browse/SIPAD-110) · [develop en 48d25bd](https://github.com/PaulMoralesG/sipad-uees/commit/48d25bd7f028f092a5757235a6e78736d2f91afe)

La prueba recorrió el flujo desde el acceso hasta el envío a revisión de una propuesta. Quedan por ejecutar la aprobación, la publicación y la consulta del horario publicado.

## Entorno y datos

Se migró una base SQLite en memoria y se ejecutó la carga de [SIPAD-92](../sprint3/qa/datos_semilla_SIPAD-92.md). La prueba usó el cliente HTTP de Django, con inicio de sesión y comprobación CSRF, con cuentas sintéticas de Coordinación académica y Docente.

En una base aislada, desde `src`:

```bash
python manage.py migrate
python manage.py cargar_datos_qa_sipad
python manage.py check
python manage.py test --noinput
```

El período `QA-2027-1` quedó con 2 carreras, 10 cursos, 8 docentes, 8 recursos, 16 franjas de disponibilidad y 12 paralelos.

## Resultado por paso

| Paso | Acción | Resultado observado |
| --- | --- | --- |
| Acceso | Entrar por `/login/` con cada rol y comprobar la sesión. | Ambos roles llegaron a Inicio con la sesión iniciada. |
| Catálogos | Como Coordinación, abrir estructura, oferta, períodos, docentes y recursos. | Las cinco vistas respondieron HTTP 200 con los datos semilla cargados. |
| Disponibilidad | Como Docente, abrir Mi disponibilidad para `QA-2027-1`. | La vista respondió HTTP 200 y mostró el lunes de 07:00 a 13:00 en la cuadrícula y el miércoles de 07:00 a 10:00 en las franjas individuales. |
| Demanda | Como Coordinación, filtrar la demanda por `QA-2027-1`. | Se listaron los 12 paralelos del período. |
| Propuesta y calendario | Generar la versión 1 para cada carrera y abrir su calendario. | Ambas propuestas quedaron en Borrador y cada calendario mostró cero choques. |
| Envío a revisión | Desde el calendario, enviar la propuesta de Software como Coordinación. | La propuesta pasó a En revisión, volvió al calendario con cero choques y quedó un evento `ENVIAR_REVISION` en la bitácora. |

### Cobertura de generación

| Carrera | Paralelos asignados | Cobertura | Choques del calendario |
| --- | ---: | ---: | ---: |
| Software (`QA92-SW`) | 6 de 6 | 100 % | 0 |
| Ciencia de Datos (`QA92-CD`) | 5 de 6 | 83,33 % | 0 |

El motor reportó el paralelo `QA92-C10 / P01` de Ciencia de Datos como no asignado. Requiere 46 cupos y el aula compatible de mayor capacidad admite 45. Es el caso de control previsto en los datos semilla y se conserva en la cifra de cobertura.

**Regresión en SQLite.** `manage.py check` terminó sin incidencias. La suite detectó 194 pruebas, con 192 aprobadas y dos omisiones esperadas en casos que requieren bloqueo por fila. La cobertura automatizada incluye el [motor con los datos semilla](../../src/horarios/test_generador_horario.py), el [calendario de choques](../../src/horarios/test_pantalla_choques.py) y el [control de roles y choques al enviar a revisión](../../src/horarios/tests.py).

Evidencia previa del [primer recorrido del MVP](https://sipad-uees.atlassian.net/browse/SIPAD-110?focusedCommentId=10561), el [cierre de QA del motor](https://sipad-uees.atlassian.net/browse/SIPAD-106?focusedCommentId=10608) y la [regresión de generación](https://sipad-uees.atlassian.net/browse/SIPAD-32?focusedCommentId=10622).

## Capturas del recorrido

Las capturas se tomaron en el navegador con el período sintético `QA-2027-1` y el mismo código de aplicación del corte `48d25bd`.

### Demanda del período

El filtro de período muestra 11 registros de demanda y 12 paralelos.

![Demanda académica de QA-2027-1 con 12 paralelos generados](evidencia/sipad-110/01-demanda.jpg)

### Propuestas generadas

Software asignó sus 6 paralelos y quedó en Borrador (v1).

![Propuesta de Software en Borrador con 6 de 6 paralelos asignados](evidencia/sipad-110/02-propuesta-software.jpg)

Ciencia de Datos asignó 5 de 6. La tabla explica por qué quedó pendiente el paralelo de 46 cupos cuando la capacidad máxima compatible era de 45.

![Propuesta de Ciencia de Datos con 5 de 6 paralelos y el motivo del faltante](evidencia/sipad-110/03-propuesta-ciencia-datos.jpg)

### Envío a revisión

El calendario de Software muestra la versión 1 **En revisión** y cero choques de docente, aula o paralelo.

![Calendario semanal de Software en revisión y sin choques](evidencia/sipad-110/04-calendario-en-revision.jpg)

## Pruebas pendientes para el cierre

Los pasos siguen el [plan de regresión](../sprint2/qa/plan_pruebas_SIPAD-49.md#6-regresión-para-los-siguientes-sprints).

| Caso | Qué falta comprobar | Entrega de la que depende |
| --- | --- | --- |
| RG-02 · Importación Excel | Subir filas válidas e inválidas en un mismo archivo. Verificar que se guardan las válidas y se reporta el motivo por fila inválida. La demanda de este corte se cargó con el comando de semillas. | [SIPAD-31](https://sipad-uees.atlassian.net/browse/SIPAD-31) y [QA SIPAD-103](https://sipad-uees.atlassian.net/browse/SIPAD-103?focusedCommentId=10623) |
| RG-08 · Ajuste manual | Desde la pantalla, mover un bloque válido, comprobar el rechazo de un movimiento con choque, deshacer el último cambio y verificar que los horarios aprobados o publicados conservan sus datos. | [SIPAD-124](https://sipad-uees.atlassian.net/browse/SIPAD-124) y [QA SIPAD-125](https://sipad-uees.atlassian.net/browse/SIPAD-125?focusedCommentId=10562) |
| RG-06 · Aprobar y publicar | Con cuentas separadas, probar que Dirección aprueba o rechaza con observación y que Coordinación publica. Comprobar que se rechazan los saltos de estado, las operaciones de otros roles y las propuestas con choques o clases pendientes. Verificar la bitácora. | [SIPAD-126](https://sipad-uees.atlassian.net/browse/SIPAD-126), [SIPAD-127](https://sipad-uees.atlassian.net/browse/SIPAD-127) y [QA SIPAD-128](https://sipad-uees.atlassian.net/browse/SIPAD-128?focusedCommentId=10563) |
| RG-07 · Consultar horario vigente | Publicar V1, abrir una corrección V2 y comprobar que V1 sigue visible hasta que se publique V2. Verificar filtros por docente, aula y paralelo en escritorio y móvil. | [SIPAD-129](https://sipad-uees.atlassian.net/browse/SIPAD-129), [SIPAD-130](https://sipad-uees.atlassian.net/browse/SIPAD-130) y [QA SIPAD-131](https://sipad-uees.atlassian.net/browse/SIPAD-131?focusedCommentId=10564) |

Para completar el recorrido, usar la propuesta de Software como escenario de publicación y conservar Ciencia de Datos como escenario con un paralelo sin asignar. Registrar en esta tabla la versión probada y el resultado de cada caso. Si aparece un defecto, enlazar la incidencia de Jira y repetir el caso después de la corrección.
