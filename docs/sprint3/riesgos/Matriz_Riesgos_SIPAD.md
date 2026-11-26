# Matriz de riesgos del proyecto SIPAD

**Sprint 3 · SIPAD-108 · Corte: 26/11/2026**

| Versión | Fecha | Elaborado por | Revisado por | Aprobado por | Cambios |
|---|---|---|---|---|---|
| 1.0 | 26/11/2026 | Paúl Morales (Scrum Master) | Alejandro Salgado (QA), pendiente | Edwin Baque (Product Owner), pendiente | Versión inicial con corte al 26/11 |
| 1.1 | 26/11/2026 | Paúl Morales (Scrum Master) | Alejandro Salgado (QA) | Edwin Baque (Product Owner), pendiente | Ajustes de QA a R04, R08 y R09 e incorporación del riesgo residual del esquema |

La matriz registra los riesgos del proyecto SIPAD al corte del Sprint 3: las amenazas que pueden impedir la entrega del 02/12/2026 y las oportunidades que pueden acelerarla. Se integra al Documento Visión del Sprint 3 ([SIPAD-121](https://sipad-uees.atlassian.net/browse/SIPAD-121)) junto con la [matriz de calidad](../calidad/Matriz_Calidad_SIPAD.md) y se revisa en cada reunión del equipo hasta el cierre del Sprint 4.

## 1. Criterios de evaluación

Un riesgo es un evento incierto que, si ocurre, afecta al menos un objetivo del proyecto: alcance, plazo, calidad o el equipo. Se registran en ambos sentidos: **amenazas** (efecto negativo) y **oportunidades** (efecto positivo).

**Análisis cualitativo.** Todos los riesgos se califican con probabilidad e impacto en tres niveles. El nivel resulta de multiplicar ambos valores.

| Valor | Probabilidad | Impacto |
|---|---|---|
| 3 – Alta | Es más probable que ocurra que no (> 60 %) | Compromete la entrega del Sprint o una historia crítica (HU01 a HU11, HU16) |
| 2 – Media | Puede ocurrir (30 % a 60 %) | Retrasa tareas o exige retrabajo sin comprometer la entrega |
| 1 – Baja | Es poco probable (< 30 %) | Efecto menor, se absorbe dentro del Sprint |

| Nivel | Puntaje (P × I) | Tratamiento |
|---|---|---|
| **Alto** | 6 a 9 | Respuesta inmediata, seguimiento diario y análisis cuantitativo |
| **Medio** | 3 a 4 | Respuesta planificada y seguimiento en cada reunión |
| **Bajo** | 1 a 2 | Se acepta y se vigila su disparador |

**Estrategias de respuesta.** Para amenazas: escalar, evitar, transferir, mitigar o aceptar. Para oportunidades: escalar, explotar, compartir, mejorar o aceptar.

**Responsable del riesgo.** Cada riesgo tiene un dueño que vigila su disparador y coordina la respuesta con el equipo. El dueño no es necesariamente quien causa el riesgo ni el único que actúa sobre él.

**Categorías.** Tecnología, integración, personas (incluye el factor bus), gestión del proyecto, alcance y requisitos, y calidad.

## 2. Registro de riesgos individuales

### 2.1 Amenazas

| ID | Categoría | Descripción | Causa | P | I | Nivel | Estrategia | Acción de respuesta | Responsable | Disparador | Estado |
|---|---|---|---|---|---|---|---|---|---|---|---|
| R01 | Gestión del proyecto | El desarrollo del Sprint 3 no se completa a tiempo para la entrega del 02/12. | Al 26/11 más de 50 tareas del Sprint siguen abiertas y la mayoría vence entre el 27 y el 30/11. | 3 | 3 | **Alto (9)** | Mitigar | Priorizar las historias críticas (HU01 a HU11 y HU16), revisar Jira y GitHub dos veces al día y reasignar las tareas sin avance. Las historias secundarias pasan al Sprint 4. | Paúl Morales (Scrum Master) | Menos del 50 % de las tareas del Sprint en revisión al 28/11. | Abierto |
| R02 | Personas | Integrantes con baja disponibilidad o respuesta tardía no entregan sus tareas a tiempo. | Trabajo y otras asignaturas entre semana; comunicación irregular en el grupo. | 3 | 3 | **Alto (9)** | Mitigar y escalar | Compromiso diario con tarea y hora de entrega. Una tarea sin rama ni avance en 24 h se reasigna con acuerdo del QA. Si persiste, se informa a la docente. | Paúl Morales (Scrum Master) | Tarea vencida sin rama en GitHub ni cambio de estado en Jira. | En seguimiento |
| R03 | Alcance y requisitos | El producto llega a la revisión sin pantallas para el usuario final y solo se opera desde el administrador de Django. | Las pantallas UT5 empezaron tarde; el administrador de Django cubre los datos pero no es para usuarios finales. | 3 | 3 | **Alto (9)** | Mitigar | Priorizar las pantallas de las historias críticas (inicio de sesión, disponibilidad docente, propuesta y choques de horario) y reutilizar las plantillas base y los wireframes aprobados. | Cristian David Mejía (Frontend) | Ninguna pantalla UT5 en revisión al 29/11. | Abierto |
| R04 | Calidad | La revisión de QA se convierte en cuello de botella. | Un solo revisor para todos los PR; PR grandes que agrupan varias historias. | 2 | 2 | Medio (4) | Mitigar | Un PR por historia con la plantilla completa y pasos de prueba. El Scrum Master revisa la forma antes del QA; el QA revisa el contenido. | Alejandro Salgado (Arquitectura y QA) | Más de tres PR esperando revisión por más de 24 h. | Abierto |
| R05 | Personas (factor bus) | El proyecto depende de pocas personas: QA y arquitectura (Alejandro) y el motor de horarios (Wilson). | Conocimiento concentrado; poca documentación técnica compartida. | 2 | 3 | **Alto (6)** | Mitigar | Documentar decisiones en cada PR y en `docs/`, explicar el motor en una reunión del equipo y dejar pruebas automatizadas como respaldo del conocimiento. | Paúl Morales (Scrum Master) | Ausencia de una persona clave por más de dos días. | Abierto |
| R06 | Tecnología | El motor de horarios (HU10 y HU11) no cumple las reglas a tiempo. | Restricciones combinadas (docente, aula, paralelo, jornadas, pausas) y poca experiencia previa con Django. | 2 | 3 | **Alto (6)** | Mitigar | Entregar una primera versión incremental, probar con los datos semilla de SIPAD-92 y dejar las reglas configurables (HU16) para el ajuste. | Wilson Muñoz (Backend, motor de horarios) | SIPAD-100 sin PR al 29/11. | Abierto |
| R07 | Integración | Fallos al pasar de SQLite a PostgreSQL en la nube (conexión, migraciones, concurrencia). | Ambiente compartido nuevo; diferencias de comportamiento entre motores. | 2 | 2 | Medio (4) | Mitigar | Probar primero en un PostgreSQL aislado con el plan de pruebas de concurrencia; configurar la conexión solo por variables de entorno. | Alejandro Salgado (Arquitectura y QA) | Una prueba pasa en SQLite y falla en PostgreSQL. | En seguimiento |
| R08 | Tecnología (seguridad) | Es posible que se usen sin autorización credenciales de PostgreSQL o PythonAnywhere expuestas en el repositorio. | Se detectaron valores en los campos de contraseña del README de `develop`. Su vigencia está por confirmar. | 2 | 3 | **Alto (6)** | Mitigar | Registrar la exposición, confirmar la vigencia con cada responsable y rotar o revocar de inmediato cualquier credencial real. Retirar los valores del README y configurar los secretos fuera del repositorio. | Alejandro Salgado (Arquitectura y QA) | Campos de contraseña con valores en el README de `develop`. | Exposición detectada; vigencia por confirmar |
| R09 | Integración | El entorno previsto en PythonAnywhere puede quedar indisponible para la demostración. | El [README](../../../README.md) identifica el proveedor. Están pendientes la configuración de Django y la prueba de conectividad con PostgreSQL externo. | 2 | 2 | Medio (4) | Mitigar | Comprobar el arranque de Django y la conexión a PostgreSQL desde PythonAnywhere. Mantener la demostración local como respaldo si el entorno remoto no está listo. | Alejandro Salgado (Arquitectura y QA) | Al 30/11, el arranque o la conexión a PostgreSQL desde el entorno remoto sigue sin validar. | Abierto |
| R10 | Integración | Conflictos al integrar ramas en `develop`. | Ramas largas y varias migraciones sobre los mismos modelos. | 2 | 2 | Medio (4) | Mitigar | Actualizar la rama con `develop` antes de abrir el PR y una migración por historia. | Christian Cela (Backend, API e integración) | PR con conflictos o migraciones duplicadas. | En seguimiento |
| R11 | Alcance y requisitos | Cambios de alcance por observaciones de la docente o del PO cerca de la entrega. | Revisiones de tutoría y validación de wireframes en curso. | 2 | 2 | Medio (4) | Mitigar | Registrar y evaluar cada cambio con el procedimiento de gestión de cambios (SIPAD-109) antes de aceptarlo en el Sprint. | Edwin Baque (Product Owner) | Observación nueva que afecte una historia en curso. | Abierto |
| R12 | Gestión del proyecto | Error en la entrega en Blackboard, que admite un solo intento. | Varios documentos y formatos que consolidar a última hora. | 1 | 3 | Medio (3) | Evitar | Lista de verificación de SIPAD-88, revisión del PO y del QA el 01/12 y subida el 02/12 con dos días de margen ante el límite del 04/12. | Paúl Morales (Scrum Master) | Documento sin revisar al 01/12. | Abierto |
| R13 | Gestión del proyecto | Retraso en la aprobación del PO (SIPAD-139). | Disponibilidad del PO. | 1 | 2 | Bajo (2) | Aceptar | Enviar los wireframes con anticipación y recordar el plazo del 28/11. | Paúl Morales (Scrum Master) | Sin respuesta del PO al 28/11. | Abierto |
| R14 | Integración | Reaparece una definición SQL del esquema que diverge de los modelos de Django y genera retrabajo al integrar. | La coexistencia de dos definiciones se mitigó en [SIPAD-50](https://sipad-uees.atlassian.net/browse/SIPAD-50) al adoptar los modelos y las migraciones de Django como [fuente única](../../sprint2/diccionario_datos.md). | 1 | 2 | Bajo (2) | Mitigar | Mantener los cambios de esquema en migraciones de Django y comprobarlo al revisar los PR de base de datos. | Alejandro Salgado (Arquitectura y QA) | Un PR propone crear o modificar tablas mediante SQL por fuera de las migraciones de Django. | Mitigado |

### 2.2 Oportunidades

| ID | Categoría | Descripción | P | I | Nivel | Estrategia | Acción de respuesta | Responsable | Estado |
|---|---|---|---|---|---|---|---|---|---|
| O01 | Tecnología | Reutilizar vistas genéricas, formularios y plantillas de Django para acelerar los CRUD y las pantallas. | 3 | 2 | **Alto (6)** | Explotar | Usar una plantilla base común y un patrón de CRUD compartido por todas las historias de datos. | Cristian David Mejía (Frontend) | Abierto |
| O02 | Calidad | Los datos semilla (SIPAD-92) y las pruebas automatizadas aceleran la verificación de QA. | 3 | 2 | **Alto (6)** | Mejorar | Ejecutar la suite y los datos semilla en cada PR y adjuntar la salida como evidencia. | Alejandro Salgado (Arquitectura y QA) | En seguimiento |
| O03 | Gestión del proyecto | La integración entre Jira y GitHub automatiza el seguimiento del tablero. | 3 | 1 | Medio (3) | Explotar | Nombrar ramas, commits y PR con la clave de Jira para enlazarlos al tablero sin trabajo manual. | Paúl Morales (Scrum Master) | En seguimiento |
| O04 | Integración | El entorno previsto en PythonAnywhere permite mostrar el sistema en línea en la revisión. | 2 | 2 | Medio (4) | Explotar | Preparar la publicación según el README y validar el entorno cuando las pantallas críticas estén integradas. | Alejandro Salgado (Arquitectura y QA) | Abierto |
| O05 | Alcance y requisitos | Pasar historias secundarias al Sprint 4 libera capacidad para las críticas. | 2 | 2 | Medio (4) | Mejorar | Acordar con el PO qué historias secundarias se mueven y registrarlo como cambio. | Edwin Baque (Product Owner) | Abierto |

## 3. Mapa de calor

Ubicación de cada riesgo según su probabilidad (filas) e impacto (columnas). Las oportunidades se marcan con O.

| Probabilidad \ Impacto | Bajo (1) | Medio (2) | Alto (3) |
|---|---|---|---|
| **Alta (3)** | O03 | O01 · O02 | R01 · R02 · R03 |
| **Media (2)** | | R04 · R07 · R09 · R10 · R11 · O04 · O05 | R05 · R06 · R08 |
| **Baja (1)** | | R13 · R14 | R12 |

## 4. Análisis cuantitativo de los riesgos prioritarios

Se aplica a las amenazas de nivel alto. El impacto esperado en horas de trabajo del equipo se calcula como probabilidad × impacto. El resultado, redondeado a horas enteras, ayuda a priorizar las respuestas. La estimación del 60 % para R04 corresponde al nivel medio de probabilidad y deja su puntaje en 4.

| ID | Probabilidad estimada | Impacto (horas del equipo) | Impacto esperado (horas) | Costo de la respuesta (horas) |
|---|---|---|---|---|
| R01 | 70 % | 60 | 42 | 6 (seguimiento y repriorización) |
| R02 | 70 % | 40 | 28 | 4 (seguimiento y reasignación) |
| R03 | 65 % | 45 | 29 | 8 (plantilla base y priorización) |
| R05 | 40 % | 30 | 12 | 5 (documentación y reunión técnica) |
| R06 | 50 % | 35 | 18 | 6 (versión incremental y pruebas) |
| R08 | 35 % | 15 | 5 | 1 (rotación y configuración de secretos) |
| **Total** | | | **134** | **30** |

El costo estimado de cada respuesta es menor que el impacto esperado de su amenaza. R01, R02 y R03 están relacionados porque la disponibilidad del equipo determina el avance del código y de las pantallas. Sus impactos pueden superponerse, por lo que el total sirve como referencia de priorización.

## 5. Riesgo general del proyecto

Al corte del 26/11/2026 la exposición general del proyecto es **alta**. De 14 amenazas, 6 tienen nivel alto, 6 nivel medio y 2 nivel bajo. El riesgo bajo R14 está mitigado y se vigila su disparador. La principal fuente de riesgo es la **capacidad del equipo frente al plazo**. El diseño (wireframes de HU07 a HU20) está terminado y aprobado por QA y la mayor parte del código y las pantallas sigue pendiente a seis días de la entrega.

Las oportunidades O01 y O02 son las de mayor efecto para reducir esa exposición, porque acortan el tiempo de desarrollo y de verificación.

## 6. Seguimiento

- El Scrum Master revisa la matriz en cada reunión del equipo y actualiza probabilidad, impacto y estado.
- Los disparadores se vigilan en Jira y GitHub dos veces al día hasta el 02/12.
- Un riesgo que ocurre se registra como impedimento en Jira y su acción se asigna a un responsable con fecha.
- Un riesgo se cierra cuando pasa su ventana de ocurrencia o cuando la respuesta elimina la causa.
- La versión final de la matriz se integra al Documento Visión del Sprint 3 el 01/12.
