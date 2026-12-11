# Pruebas integrales del MVP de SIPAD

**Corte del 10 de diciembre de 2026 · Informe para revisión**

[SIPAD-110](https://sipad-uees.atlassian.net/browse/SIPAD-110) · [Referencia de develop para esta revisión, 18d4aa2](https://github.com/PaulMoralesG/sipad-uees/commit/18d4aa2711740d0bbb018ebd1e2dbeb5970e9fd7)

Se comprobó el recorrido del MVP en entorno aislado y en Render, desde el registro manual de demanda hasta la publicación y la consulta del horario. El corte incluye la descarga directa en PDF, la revisión visual y la decisión del PO sobre Dirección. El alcance de Estudiante y el resaltado del menú lateral se verificaron en Render, y ambas incidencias quedaron cerradas en Jira. No quedan verificaciones pendientes en Render.

## Recorrido inicial del 1 de diciembre

El primer corte cubrió acceso, catálogos, disponibilidad, demanda, generación, calendario y envío a revisión. Sus resultados y capturas corresponden a [develop en 48d25bd](https://github.com/PaulMoralesG/sipad-uees/commit/48d25bd7f028f092a5757235a6e78736d2f91afe).

### Entorno y datos

Se migró una base SQLite en memoria y se ejecutó la carga de [SIPAD-92](../sprint3/qa/datos_semilla_SIPAD-92.md). La prueba usó el cliente HTTP de Django, con inicio de sesión y comprobación CSRF, con cuentas sintéticas de Coordinación académica y Docente.

En una base aislada, desde `src`:

```bash
python manage.py migrate
python manage.py cargar_datos_qa_sipad
python manage.py check
python manage.py test --noinput
```

El período `QA-2027-1` quedó con 2 carreras, 10 cursos, 8 docentes, 8 recursos, 16 franjas de disponibilidad y 12 paralelos.

### Resultado por paso

| Paso | Acción | Resultado observado |
| --- | --- | --- |
| Acceso | Entrar por `/login/` con cada rol y comprobar la sesión. | Ambos roles llegaron a Inicio con la sesión iniciada. |
| Catálogos | Como Coordinación, abrir estructura, oferta, períodos, docentes y recursos. | Las cinco vistas respondieron HTTP 200 con los datos semilla cargados. |
| Disponibilidad | Como Docente, abrir Mi disponibilidad para `QA-2027-1`. | La vista respondió HTTP 200 y mostró el lunes de 07:00 a 13:00 en la cuadrícula y el miércoles de 07:00 a 10:00 en las franjas individuales. |
| Demanda | Como Coordinación, filtrar la demanda por `QA-2027-1`. | Se listaron los 12 paralelos del período. |
| Propuesta y calendario | Generar la versión 1 para cada carrera y abrir su calendario. | Ambas propuestas quedaron en Borrador y cada calendario mostró cero choques. |
| Envío a revisión | Desde el calendario, enviar la propuesta de Software como Coordinación. | La propuesta pasó a En revisión, volvió al calendario con cero choques y quedó un evento `ENVIAR_REVISION` en la bitácora. |

#### Cobertura de generación

| Carrera | Paralelos asignados | Cobertura | Choques del calendario |
| --- | ---: | ---: | ---: |
| Software (`QA92-SW`) | 6 de 6 | 100 % | 0 |
| Ciencia de Datos (`QA92-CD`) | 5 de 6 | 83,33 % | 0 |

El motor reportó el paralelo `QA92-C10 / P01` de Ciencia de Datos como no asignado. Requiere 46 cupos y el aula compatible de mayor capacidad admite 45. Es el caso de control previsto en los datos semilla y se conserva en la cifra de cobertura.

**Regresión en SQLite.** `manage.py check` terminó sin incidencias. La suite detectó 194 pruebas, con 192 aprobadas y dos omisiones esperadas en casos que requieren bloqueo por fila. La cobertura automatizada incluye el [motor con los datos semilla](../../src/horarios/test_generador_horario.py), el [calendario de choques](../../src/horarios/test_pantalla_choques.py) y el [control de roles y choques al enviar a revisión](../../src/horarios/tests.py).

Evidencia previa del [primer recorrido del MVP](https://sipad-uees.atlassian.net/browse/SIPAD-110?focusedCommentId=10561), el [cierre de QA del motor](https://sipad-uees.atlassian.net/browse/SIPAD-106?focusedCommentId=10608) y la [regresión de generación](https://sipad-uees.atlassian.net/browse/SIPAD-32?focusedCommentId=10622).

### Capturas del recorrido inicial

Las capturas se tomaron en el navegador con el período sintético `QA-2027-1` y el mismo código de aplicación del corte `48d25bd`.

#### Demanda del período

El filtro de período muestra 11 registros de demanda y 12 paralelos.

![Demanda académica de QA-2027-1 con 12 paralelos generados](evidencia/sipad-110/01-demanda.jpg)

#### Propuestas generadas

Software asignó sus 6 paralelos y quedó en Borrador (v1).

![Propuesta de Software en Borrador con 6 de 6 paralelos asignados](evidencia/sipad-110/02-propuesta-software.jpg)

Ciencia de Datos asignó 5 de 6. La tabla explica por qué quedó pendiente el paralelo de 46 cupos cuando la capacidad máxima compatible era de 45.

![Propuesta de Ciencia de Datos con 5 de 6 paralelos y el motivo del faltante](evidencia/sipad-110/03-propuesta-ciencia-datos.jpg)

#### Envío a revisión

El calendario de Software muestra la versión 1 **En revisión** y cero choques de docente, aula o paralelo.

![Calendario semanal de Software en revisión y sin choques](evidencia/sipad-110/04-calendario-en-revision.jpg)

## Evidencia posterior al recorrido inicial

### Perfiles, acceso y reglas

- **4 de diciembre.** Se repitió el recorrido en [develop c007d4d](https://github.com/PaulMoralesG/sipad-uees/commit/c007d4deab51710a211e6942909d3f0f8c5e97db). La matriz cubrió los seis roles, un Docente sin ficha y una cuenta sin rol, con 109 solicitudes HTTP. Se verificaron el alta, los roles múltiples, la persistencia de disponibilidad y el correo de confirmación capturado localmente. Software volvió a asignar 6/6 y Ciencia de Datos 5/6, con cero choques en ambos. Dirección pudo consultar la propuesta enviada a revisión. PostgreSQL 16.15 registró 194 aprobadas y SQLite 192 aprobadas con 2 omisiones. [Evidencia de perfiles](https://sipad-uees.atlassian.net/browse/SIPAD-110?focusedCommentId=10689).
- **Correcciones integradas por #121.** Inicio aplica el mismo criterio que el menú, respeta la unión de roles y exige permiso de lectura para mostrar Auditoría. Se validó el rechazo de correos duplicados entre cuentas activas al crear, editar o reactivar, y la conservación del acceso a Disponibilidad. El diálogo de confirmación conserva el botón original y se aplica a un solo envío. Se verificaron Cancelar, Escape, retorno de foco y una eliminación sintética en escritorio y a 390 px. La combinación con develop ejecutó 226 casos en SQLite, con 2 omisiones. [Revisión #121](https://github.com/PaulMoralesG/sipad-uees/pull/121#pullrequestreview-6225097824) · [Merge ac41c84](https://github.com/PaulMoralesG/sipad-uees/commit/ac41c842c7d59cc557b671829cd883cf5408e37b) · [SIPAD-110](https://sipad-uees.atlassian.net/browse/SIPAD-110?focusedCommentId=10716).
- **Correo y regresiones previas.** Render entregó los correos de recuperación y de confirmación de disponibilidad. El cambio de contraseña y el rechazo de un enlace reutilizado se comprobaron en local. HU07 y HU08 quedaron conformes y el registro manual de demanda sigue cubierto. El cierre de HU16 verificó carga, tipos, rangos, precedencia, permisos y el efecto de las reglas en la generación. El motor también pasó la regresión de la sesión de 07:57 a 08:42 con una pausa de 12 minutos y el filtro de tipo de aula. [SIPAD-65](https://sipad-uees.atlassian.net/browse/SIPAD-65?focusedCommentId=10617) · [SIPAD-103](https://sipad-uees.atlassian.net/browse/SIPAD-103?focusedCommentId=10675) · [SIPAD-105](https://sipad-uees.atlassian.net/browse/SIPAD-105?focusedCommentId=10607) · [SIPAD-32](https://sipad-uees.atlassian.net/browse/SIPAD-32?focusedCommentId=10622).

### Ajuste manual, publicación y consulta

La integración de las pantallas de ajuste, aprobación y consulta resolvió los conflictos que se habían registrado en el [corte del 6 de diciembre](https://sipad-uees.atlassian.net/browse/SIPAD-110?focusedCommentId=10711).

| Caso | Resultado y alcance | Evidencia |
| --- | --- | --- |
| RG-08 · HU12, ajuste manual | #117 integró el calendario de ajuste y pasó 28/28 pruebas dirigidas en develop el 06/12. El PO confirmó que un movimiento fuera de disponibilidad debe bloquearse, avisar y conservar la posición. #127 lo corrigió tanto en la vista previa como al guardar. En local se verificaron franjas contiguas, guardado, Deshacer, rechazo de horarios fuera de Borrador y reversión de todo el lote si cambia la disponibilidad antes de guardar. #127 pasó 248/248 en PostgreSQL 16 y 39/39 dirigidas en SQLite. | [#117](https://github.com/PaulMoralesG/sipad-uees/pull/117) · [Decisión del PO](https://sipad-uees.atlassian.net/browse/SIPAD-34?focusedCommentId=10731) · [Evidencia #127](https://github.com/PaulMoralesG/sipad-uees/pull/127#issuecomment-7496258421) · [Merge e410146](https://github.com/PaulMoralesG/sipad-uees/commit/e410146deb25bc69aa2024739fe8c144fdbb8de0) |
| RG-06 · HU13, aprobación y publicación | #124 cubrió transiciones, permisos, observaciones inválidas y protección de versiones anteriores. #120 pasó el recorrido en navegador local con servicios reales. Un rechazo sin observación conservó el estado. El rechazo con observación abrió una V2 en Borrador. Coordinación la envió a revisión, Dirección la aprobó y Coordinación la publicó. La pantalla, el servicio y la API limitan las decisiones a la carrera asignada, también para una cuenta con Dirección y Coordinación. En PostgreSQL hubo 294 aprobadas y 1 omitida. En SQLite, 292 aprobadas y 3 omitidas. | [#124](https://github.com/PaulMoralesG/sipad-uees/pull/124) · [Revisión #120](https://github.com/PaulMoralesG/sipad-uees/pull/120#pullrequestreview-6229766768) · [Merge 2c1fa9a](https://github.com/PaulMoralesG/sipad-uees/commit/2c1fa9a7d9cc8d0f9beaf02dc6566264730e84f7) · [SIPAD-128](https://sipad-uees.atlassian.net/browse/SIPAD-128?focusedCommentId=10765) |
| RG-07 · HU14, consulta del publicado | Con la API real, V1 se mantuvo vigente mientras V2 estaba en borrador, revisión o aprobada. Publicar V2 actualizó la consulta y conservó V1 como antecedente. #125 pasó 7/7 pruebas dirigidas. #119 alineó los accesos de Docente, Estudiante y Coordinación, incluyó el acceso desde Inicio y conservó filtros en la vista de impresión. A 390 px se cotejaron clase, franja y aula. #119 pasó 261/261 pruebas en PostgreSQL y 50/50 dirigidas en SQLite. En el recorrido posterior de #120, la vista de impresión de V2 conservó el filtro Aula. | [#125](https://github.com/PaulMoralesG/sipad-uees/pull/125) · [Revisión #119](https://github.com/PaulMoralesG/sipad-uees/pull/119#pullrequestreview-6227813725) · [Decisión del PO](https://sipad-uees.atlassian.net/browse/SIPAD-37?focusedCommentId=10732) · [SIPAD-131](https://sipad-uees.atlassian.net/browse/SIPAD-131?focusedCommentId=10738) |

La combinación de #120, #127 y #128 pasó **68 de 68 pruebas dirigidas en SQLite y 68 de 68 en PostgreSQL 16**, antes de su integración a develop. [Constancia de integración y pruebas](https://sipad-uees.atlassian.net/browse/SIPAD-149?focusedCommentId=10774).

### Demostración y mejoras de interfaz

| Entrega | Resultado | Estado al corte |
| --- | --- | --- |
| Datos DEMO y pantalla vacía · SIPAD-149 | La carga se limita a períodos DEMO, conserva las franjas existentes y agrega disponibilidad en espacios libres. Dos ejecuciones dejaron tres borradores con bloques y cero choques, sin duplicar versiones. Pasaron 20/20 pruebas dirigidas por motor. | #128 integrado. Verificado en Render según el apartado siguiente. [Revisión #128](https://github.com/PaulMoralesG/sipad-uees/pull/128#pullrequestreview-6229814624) · [Merge 56536f0](https://github.com/PaulMoralesG/sipad-uees/commit/56536f0ea0ed35081d2fde075dc194cf0ab8f51a). |
| Tarjetas de Inicio · SIPAD-150 | Se retiró la línea «Responsable». Los módulos y permisos se comprobaron con Administración, Dirección y una cuenta sin rol. Pasaron 27/27 pruebas dirigidas en SQLite. | #126 integrado y validado en Render. [Revisión #126](https://github.com/PaulMoralesG/sipad-uees/pull/126#pullrequestreview-6227904419) · [Cierre en Jira](https://sipad-uees.atlassian.net/browse/SIPAD-150?focusedCommentId=10749). |
| Confirmaciones de estado · SIPAD-147 | Se probaron Cancelar, Escape y el diálogo para quitar un curso a 390 px. Confirmar solo quita el vínculo, envía a revisión o genera una versión, según la acción. En reglas, confirmar dos veces el mismo estado conserva ese estado y genera un solo movimiento de auditoría. 308 casos por motor, con 1 omisión en PostgreSQL y 3 en SQLite. | [#129 integrado](https://github.com/PaulMoralesG/sipad-uees/commit/99848f3c6dec8efe31d7f520fefdb80a640f438c) y revalidado en Render el 08/12. [Revisión #129](https://github.com/PaulMoralesG/sipad-uees/pull/129#pullrequestreview-6230539008) · [Jira](https://sipad-uees.atlassian.net/browse/SIPAD-147?focusedCommentId=10778). |
| Accesibilidad base · SIPAD-148 | Se verificaron Tab y Enter en ingreso y pantallas internas a 390 px, contorno en campos y selectores, títulos de formularios y etiquetas de tablas de aprobación. Se revisaron 82 rutas únicas y 162 vistas por perfil mediante HTTP. 309 casos por motor, con 1 omisión en PostgreSQL y 3 en SQLite. | [#130 integrado](https://github.com/PaulMoralesG/sipad-uees/commit/bb4d99602470233e37dc2de0ea68de964250ce3b) y revalidado en Render el 08/12. [Revisión #130](https://github.com/PaulMoralesG/sipad-uees/pull/130#pullrequestreview-6230635581) · [Jira](https://sipad-uees.atlassian.net/browse/SIPAD-148?focusedCommentId=10779). |

### Revalidación en Render del 7 de diciembre

- **Ajuste manual.** En Tecnologías de la Información, período **2027-2 DEMO**, v2, el movimiento de Fundamentos de Programación al viernes de 14:00 a 16:00 quedó bloqueado y mostró el aviso de disponibilidad. El martes a las 07:00 se marcó choque en tiempo real. El viernes de 09:00 a 11:00 se aceptó como cambio pendiente, y Deshacer devolvió la clase al lunes de 07:00 a 09:00. Guardar quedó deshabilitado al finalizar la prueba. [Caso de Render](https://sipad-r58s.onrender.com/horarios/6/ajuste/).
- **Datos DEMO.** Se observaron las versiones v1 en Borrador con bloques de [Ciencia de Datos DEMO](https://sipad-r58s.onrender.com/horarios/11/ajuste/), [Ingeniería de Software DEMO](https://sipad-r58s.onrender.com/horarios/12/ajuste/) y [Tecnologías de la Información DEMO](https://sipad-r58s.onrender.com/horarios/13/ajuste/). El [borrador vacío de Ciencias de la Computación](https://sipad-r58s.onrender.com/horarios/10/ajuste/) orientó a comprobar la demanda y la disponibilidad antes de regenerar.
- **Publicación DEMO.** Ingeniería de Software DEMO, período **2027-2-DEMO**, versión 1, recorrió Borrador → En revisión → Aprobado → Publicado. Tenía 1 de 1 paralelo asignado y cero choques. Se usó el perfil de Administración de la demo. La bitácora identificó el registro 12 en los tres eventos. [Horario publicado](https://sipad-r58s.onrender.com/horarios/12/aprobacion/) · [Envío a revisión](https://sipad-r58s.onrender.com/admin/auditoria/auditoria/123/change/) · [Aprobación](https://sipad-r58s.onrender.com/admin/auditoria/auditoria/124/change/) · [Publicación](https://sipad-r58s.onrender.com/admin/auditoria/auditoria/125/change/).
- **Consulta y PDF.** [Mi horario](https://sipad-r58s.onrender.com/horarios/mi-horario/) mostró Programación DEMO (P01), lunes de 07:00 a 09:00, aula DEMO-A-ICD y Luis Demo ISW. El PDF generado desde la vista de impresión conservó período, carrera, versión y asignación. Se inspeccionó visualmente el archivo A4 horizontal y se extrajo su texto para cotejar esos datos. El [filtro Aula](https://sipad-r58s.onrender.com/horarios/mi-horario/?carrera=7&nivel=&paralelo=&docente=&aula=8) también se conservó en el enlace de impresión.
- **Hallazgo de impresión.** Chrome agregó una segunda hoja vacía en la vista previa. Para conservar la evidencia, se guardó la página 1, que contiene el horario completo. Queda pendiente revisar la paginación predeterminada.

## Confirmaciones y accesibilidad en Render · 08/12

- **SIPAD-147.** En [ISW-2024](https://sipad-r58s.onrender.com/academico/oferta/planes/4/), [Reglas](https://sipad-r58s.onrender.com/horarios/reglas/), [la propuesta](https://sipad-r58s.onrender.com/horarios/) y [el borrador de Ciencia de Datos DEMO v2](https://sipad-r58s.onrender.com/horarios/?horario_id=14), Quitar, Desactivar, Generar y Enviar abrieron un diálogo con mensaje y botón propios. El foco empezó en Cancelar. Escape o Cancelar cerraron el diálogo, devolvieron el foco al control original y conservaron los datos y el estado tras recargar. En el diálogo de Quitar, Tab y Mayús+Tab movieron el foco entre ambos botones. Los recorridos con confirmación quedaron cubiertos en el QA local del PR.
- **SIPAD-148.** En [Inicio](https://sipad-r58s.onrender.com/) el primer Tab mostró «Saltar al contenido» con contorno visible de 3 px. Enter enfocó el contenido principal. Inicio tiene un solo encabezado de nivel 1. Ocho tablas revisadas tienen nombre accesible y sus 45 encabezados de columna tienen `scope="col"`. Las listas y los formularios de alta de [Jornadas](https://sipad-r58s.onrender.com/academico/periodos/) y [Docentes](https://sipad-r58s.onrender.com/academico/docentes/) muestran títulos de pestaña distintos. Esta revalidación en Render se hizo en escritorio.

## RG-06 · Coordinación y Dirección en Render · 08/12

Se usaron dos cuentas de QA con un solo rol cada una. Dirección tenía una única asignación a Ciencia de Datos DEMO. Se recorrió el período 2027-2-DEMO.

| Comprobación | Resultado en Render |
| --- | --- |
| Coordinación envía y consulta | Envió Ciencia de Datos DEMO v2 a revisión. Pudo consultar la lista de varias carreras. En el detalle de la v2 en revisión no aparecieron los botones Aprobar ni Rechazar. |
| Alcance de Dirección | Solo vio Ciencia de Datos DEMO en Por aprobar. El [detalle de Ciencias de la Computación](https://sipad-r58s.onrender.com/horarios/8/aprobacion/) devolvió 403. |
| Dirección rechaza y aprueba | Confirmar rechazo sin observación conservó En revisión. Con observación registrada, la [v2](https://sipad-r58s.onrender.com/horarios/14/aprobacion/) quedó Rechazada y abrió v3 en Borrador con su paralelo. Coordinación reenvió v3 y Dirección la aprobó. En el detalle aprobado, Dirección no tuvo el botón Publicar. |
| Coordinación publica | Publicó la [v3](https://sipad-r58s.onrender.com/horarios/15/aprobacion/). [Mi horario](https://sipad-r58s.onrender.com/horarios/mi-horario/) mostró Estadística DEMO P01, martes 07:00–09:00, aula DEMO-A-ISW. |
| Corrección de una publicación | Dirección no tuvo el botón Crear nueva versión. Coordinación abrió v4 en Borrador. La [consulta de vigencia](https://sipad-r58s.onrender.com/api/horarios/publicado/?periodo=3&carrera=8) conservó v3 durante Borrador y En revisión. Dirección aprobó v4 y Coordinación la publicó desde Por aprobar. La consulta devolvió solo [v4, id 16](https://sipad-r58s.onrender.com/horarios/16/aprobacion/), con el mismo paralelo asignado. |
| Hallazgo de interfaz | La [Propuesta](https://sipad-r58s.onrender.com/horarios/?horario_id=16) bloqueó el envío de v4 y el [Calendario](https://sipad-r58s.onrender.com/horarios/16/calendario/) mostró tres choques de la copia contra la v3 que iba a reemplazar (aula, docente y paralelo). En Por aprobar la v4 mostró cero choques y permitió enviarla y publicarla. [SIPAD-127](https://sipad-uees.atlassian.net/browse/SIPAD-127). |

La bitácora confirma [rechazo de v2](https://sipad-r58s.onrender.com/admin/auditoria/auditoria/140/change/), [aprobación de v3](https://sipad-r58s.onrender.com/admin/auditoria/auditoria/142/change/), [publicación de v3](https://sipad-r58s.onrender.com/admin/auditoria/auditoria/143/change/), [aprobación de v4](https://sipad-r58s.onrender.com/admin/auditoria/auditoria/146/change/) y [publicación de v4](https://sipad-r58s.onrender.com/admin/auditoria/auditoria/147/change/).

### Revalidación del PR #132 en Render · 08/12

Tras la integración de [#132](https://github.com/PaulMoralesG/sipad-uees/pull/132) en [a98883e](https://github.com/PaulMoralesG/sipad-uees/commit/a98883e70fba7bcf1ee9ebf2923e76adee96ef61), pasaron los dos casos de RG-06.

| Caso | Resultado |
| --- | --- |
| Copia de la publicación de la misma carrera | A partir de Ciencia de Datos DEMO v4 se creó v5. [Propuesta](https://sipad-r58s.onrender.com/horarios/?horario_id=17) y [Calendario](https://sipad-r58s.onrender.com/horarios/17/calendario/) habilitaron el envío y no mostraron falsos choques. Propuesta envió [v5 a En revisión](https://sipad-r58s.onrender.com/horarios/17/aprobacion/), con constancia en la [bitácora](https://sipad-r58s.onrender.com/admin/auditoria/auditoria/149/change/). [La consulta](https://sipad-r58s.onrender.com/api/horarios/publicado/?periodo=3&carrera=8&docente=) conservó v4 como vigente. |
| Choque real con otra carrera | Tecnologías de la Información DEMO v1 y la publicación de Ingeniería de Software DEMO comparten DEMO-A-ICD el lunes de 07:00 a 09:00. [Propuesta](https://sipad-r58s.onrender.com/horarios/?horario_id=13) y [Calendario](https://sipad-r58s.onrender.com/horarios/13/calendario/) mostraron un choque y bloquearon el envío. El intento desde [Por aprobar](https://sipad-r58s.onrender.com/horarios/13/aprobacion/) fue rechazado por el servicio y la v1 conservó Borrador. |

## Revalidación de disponibilidad y PDF en Render · 08/12

| Caso | Resultado |
| --- | --- |
| RG-08 · HU12 | En el [borrador v2 de Tecnologías de la Información](https://sipad-r58s.onrender.com/horarios/6/ajuste/), intentar mover Fundamentos de Programación P01 al viernes 14:00–16:00 mostró el aviso de disponibilidad y deshabilitó Mover. Tras recargar se mantuvo el lunes 07:00–09:00, aula A-102. El viernes 09:00–11:00 sí admitió el movimiento pendiente. Deshacer devolvió el bloque al lunes y deshabilitó Guardar. El [horario v4 publicado](https://sipad-r58s.onrender.com/horarios/16/ajuste/) mostró que solo se ajustan borradores. [PR #127](https://github.com/PaulMoralesG/sipad-uees/pull/127) · [SIPAD-125](https://sipad-uees.atlassian.net/browse/SIPAD-125). |
| RG-07 · PDF del publicado | Desde [Mi horario, filtrado por el aula DEMO-A-ISW](https://sipad-r58s.onrender.com/horarios/mi-horario/?carrera=8&nivel=&paralelo=&docente=&aula=7), se guardó el [PDF de Ciencia de Datos DEMO v4](evidencia/sipad-110/05-horario-ciencia-de-datos-demo-v4.pdf). Conservó el período 2027-2-DEMO, el aula y Estadística DEMO P01, martes 07:00–09:00. Chrome habitual añadió una hoja vacía. La misma URL en Chrome incógnito, con todas las páginas y márgenes predeterminados, generó una sola hoja A4 horizontal, verificada visualmente y por texto. [SIPAD-131](https://sipad-uees.atlassian.net/browse/SIPAD-131). |

### Descarga directa de Mi horario · PR #133

Tras reproducir la diferencia de paginación entre perfiles de Chrome, el [PR #133](https://github.com/PaulMoralesG/sipad-uees/pull/133) genera el PDF en SIPAD y lo descarga con los filtros del horario publicado. En la rama del PR se verificaron un PDF filtrado de una página, un PDF sin coincidencias y dos horarios extensos con encabezados repetidos y todas sus asignaciones. La suite completa de 317 casos por motor terminó sin fallos (SQLite 314 aprobados y 3 omitidos, PostgreSQL 16.15 316 aprobados y 1 omitido).

## Corte de QA del 9 de diciembre

| Caso | Resultado | Evidencia |
| --- | --- | --- |
| HU09 · Carga manual | En Render, como Administrador, se registró `DEMO-ICD101` en Ciencia de Datos DEMO, período `2027-2 DEMO`, jornada Matutina DEMO y Campus DEMO. Se generaron P01 y P02 con 17 cupos cada uno. Al filtrar y recargar persistieron el registro 9 y sus 34 cupos. La suite local verificó el alta y la bitácora como Coordinación. | [Registro en Render](https://sipad-r58s.onrender.com/demanda/9/editar/) · [Constancia de SIPAD-31](https://sipad-uees.atlassian.net/browse/SIPAD-31?focusedCommentId=10844) |
| RG-07 · PDF directo de Mi horario | Revalidado en Render después de integrar el PR #133. El cierre de SIPAD-131 aporta el resultado y la evidencia de la descarga filtrada. | [SIPAD-131](https://sipad-uees.atlassian.net/browse/SIPAD-131?focusedCommentId=10835) · [PR #133](https://github.com/PaulMoralesG/sipad-uees/pull/133) |
| Revisión visual de HU12, HU13 y HU14 | Steven entregó la revisión de HU12 y HU14 móvil contra los wireframes, y comprobó la sección de aprobación de HU13 en web con el perfil Dirección. Jira registra el cierre del entregable visual. | [SIPAD-146](https://sipad-uees.atlassian.net/browse/SIPAD-146?focusedCommentId=10838) |
| SIPAD-155 · Resaltado del menú | SQLite ejecutó 321 casos en `e232d0f`, con 318 aprobados y 3 omitidos. Tras el despliegue de `965de0e`, QA confirmó en Render, en escritorio y móvil, que Reglas de asignación, Horarios, Por aprobar y Mi horario resaltan únicamente la opción correspondiente. La incidencia quedó Finalizada. | [PR #136](https://github.com/PaulMoralesG/sipad-uees/pull/136) · [QA de cierre](https://sipad-uees.atlassian.net/browse/SIPAD-155?focusedCommentId=10853) |
| SIPAD-153 · Carrera y nivel de Estudiante | En `1713940`, SQLite ejecutó 345 casos, con 342 aprobados y 3 omitidos. Pasaron la consulta de Estudiante con ficha, el caso sin ficha y los controles por carrera y nivel en pantalla, impresión, PDF y API. La prueba adicional confirmó que al añadir el rol Docente a una cuenta Estudiante con ficha válida, la pantalla, el PDF y la API entregan el horario publicado de otra carrera. El PR #137 corrigió este caso. El cierre del 10/12 está en el apartado siguiente. | [PR #134](https://github.com/PaulMoralesG/sipad-uees/pull/134) · [Decisión del PO para HU14](https://sipad-uees.atlassian.net/browse/SIPAD-37?focusedCommentId=10818) |

## Cierre de SIPAD-153 en Render · 10/12

El [PR #137](https://github.com/PaulMoralesG/sipad-uees/pull/137) se integró en el PR #134 con el merge [128d58a](https://github.com/PaulMoralesG/sipad-uees/commit/128d58aad4cc73beb0ed45808370977c99c5b596). Así, una cuenta con los roles Estudiante y Docente conserva el alcance de su ficha. QA aprobó #134 sobre ese commit con 54 pruebas específicas en SQLite, `check` y `makemigrations --check` sin incidencias. El PR #134 llegó a develop con el merge [18d4aa2](https://github.com/PaulMoralesG/sipad-uees/commit/18d4aa2711740d0bbb018ebd1e2dbeb5970e9fd7). Ese despliegue se validó en Render con datos DEMO siguiendo la [guía de QA de SIPAD-153](https://github.com/PaulMoralesG/sipad-uees/blob/18d4aa2711740d0bbb018ebd1e2dbeb5970e9fd7/docs/sprint4/qa/QA_SIPAD-153_restriccion_estudiante.md).

| Caso | Resultado en Render |
| --- | --- |
| Estudiante y Estudiante + Docente | Ambas configuraciones consultaron solo Ciencia de Datos DEMO, nivel 1, período 2027-2-DEMO, versión 4, en [Mi horario](https://sipad-r58s.onrender.com/horarios/mi-horario/), el PDF y la API. Recibieron Estadística DEMO P01, y la API rechazó la consulta de Ingeniería de Software DEMO. Con ambos roles, pedir otra carrera y otro nivel en la pantalla y en el PDF conservó el alcance de la ficha. |
| Solo Docente | La misma cuenta, solo con el rol Docente, consultó Ingeniería de Software DEMO v1 y Programación DEMO P01 en la pantalla, el PDF y la API. Los tres PDF descargados tenían una página horizontal y coincidían con su curso. |
| Sin ficha y nivel no válido | Sin ficha, la pantalla mostró el aviso y la API devolvió una respuesta vacía. El formulario rechazó el nivel 2 y se guardó el nivel 1. Al terminar se desactivó la cuenta temporal. |
| Regresión local | La suite completa en `18d4aa2` ejecutó 350 casos en SQLite: 347 aprobados y 3 omitidos. Las omisiones son las 2 pruebas de bloqueo por fila, que SQLite no admite, y la prueba provisional de aprobación, que se reemplazó por el flujo real de SIPAD-126. |

[Visto bueno de QA en Render](https://sipad-uees.atlassian.net/browse/SIPAD-153?focusedCommentId=10859) · [Cierre de SIPAD-153](https://sipad-uees.atlassian.net/browse/SIPAD-153?focusedCommentId=10862)

## Alcance aprobado y limitación conocida

- **Excel de HU09.** La importación, la validación por fila y la carga parcial quedan en el backlog por decisión del PO. La comprobación de HU09 para el MVP se limita al registro manual. [SIPAD-151](https://sipad-uees.atlassian.net/browse/SIPAD-151).
- **SIPAD-154.** Dirección puede consultar demanda y generar propuestas para carreras fuera de su asignación. En la prueba aislada, Por aprobar respondió 403 fuera de su alcance. El PO aprobó conservar este comportamiento como limitación conocida del MVP. [Decisión y cierre en Jira](https://sipad-uees.atlassian.net/browse/SIPAD-154?focusedCommentId=10836).

## Pendientes al cierre

No quedan verificaciones pendientes en Render. La última, el alcance de Estudiante de HU14, se cerró con el despliegue `18d4aa2`, según el apartado anterior.

Los documentos finales del Sprint 4 ya recogen el alcance aprobado para Estudiante (CC-12) y el cierre de SIPAD-153. Están en revisión en el [PR #131](https://github.com/PaulMoralesG/sipad-uees/pull/131) ([SIPAD-111](https://sipad-uees.atlassian.net/browse/SIPAD-111)). Falta la guía rápida de usuario por perfil, que sustituye al manual de usuario y debe incluir ese alcance, como pide [SIPAD-153](https://sipad-uees.atlassian.net/browse/SIPAD-153). Está en Por hacer como [SIPAD-152](https://sipad-uees.atlassian.net/browse/SIPAD-152).

Ciencia de Datos de QA se conserva como control de capacidad. El [plan de regresión](../sprint2/qa/plan_pruebas_SIPAD-49.md#6-regresión-para-los-siguientes-sprints) sigue siendo la referencia para repetir los casos. SIPAD-110 registra el commit del despliegue y los resultados de este cierre.
