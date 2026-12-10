# Restricción del estudiante a su carrera y nivel (HU14, SIPAD-153)

**Historia:** HU14 Consultar mi horario, criterio 4 («Cada usuario solo consulta los horarios publicados de su carrera y nivel») · **Rama:** `feature/SIPAD-153-Restringir-horario-estudiante`

## Qué cambia

- **Ficha de estudiante.** Cada cuenta con rol Estudiante tiene una carrera y un nivel (`seguridad.FichaEstudiante`). Administración la registra en *Usuarios y roles → Ficha*. El nivel debe existir en algún plan de estudio de la carrera. Cada alta, cambio o baja queda en la bitácora (entidad `ficha_estudiante`).
- **Alcance.** `seguridad.permisos.alcance_estudiante()` calcula la carrera, el nivel y los cursos de ese nivel. Las cuatro salidas del horario publicado usan esa misma regla:
  - pantalla Mi horario;
  - vista de impresión (`?imprimir=1`);
  - descarga del PDF (`?descargar=pdf`);
  - API `GET /api/horarios/publicado/`.
- **Decisiones aplicadas:**
  - **Estudiante y Docente.** Se aplica la ficha de Estudiante en las cuatro salidas, incluso cuando la cuenta está vinculada a un docente. Los filtros de docente se aplican dentro de su alcance. La cuenta solo Docente conserva su consulta, al igual que Administración y Coordinación. [Decisión del PO](https://sipad-uees.atlassian.net/browse/SIPAD-153?focusedCommentId=10852).
  - **Sin ficha:** la pantalla muestra un aviso y no presenta ningún horario. El PDF responde 403. La API responde 200 vacía, con `motivo`.
  - **Carrera o nivel pedidos en la URL de la pantalla:** se ignoran, igual que los demás valores inválidos.
  - **Carrera ajena pedida en la API:** responde 403.
  - **Paralelo, docente y aula:** siguen disponibles, pero sus opciones salen solo de las clases de su nivel.
  - **Período:** sin `periodo`, el estudiante ve el último período en que **su** carrera tiene un horario Publicado. Con `?periodo=` también queda limitado, pero se aplica el nivel actual de la ficha.

## Pruebas automáticas

| Archivo | Casos |
|---|---|
| `src/horarios/test_restriccion_estudiante.py` | 22 casos: alcance por rol, pantalla, impresión, PDF y API (URL manipulada, otro nivel, sin ficha, carrera sin publicado, período, rol Estudiante + Docente) |
| `src/seguridad/test_ficha_estudiante.py` | 7 casos: lista de usuarios, alta, cambio y baja con bitácora, nivel inexistente, campos obligatorios y permisos |
| `src/horarios/test_pantalla_mi_horario.py` y `test_api_publicado.py` | Se ajustaron: la consulta abierta se prueba ahora con Coordinación y el estudiante de la prueba de menú tiene ficha |

La revisión inicial ejecutó 345 pruebas en SQLite y PostgreSQL 16. El ajuste de roles amplía la cobertura de pantalla, PDF y API, con un caso adicional para la API.

```bash
cd src
python manage.py test horarios.test_restriccion_estudiante seguridad.test_ficha_estudiante
```

## Validación de QA en Render (pendiente)

**Precondición.** El despliegue aplicó la migración `seguridad 0004_ficha_estudiante`. Además, los datos de demostración no alcanzan para esta prueba, por dos motivos:

- La carrera *Ingeniería de Software* (ISW) tiene plan con niveles 3, 4 y 5, pero ningún horario.
- Las carreras `DEMO-TI`, `DEMO-ISW` y `DEMO-ICD` tienen un Borrador, pero ningún plan de estudio. Sin plan, la ficha no se puede guardar: la pantalla responde «Niveles disponibles: ninguno».

Antes de empezar, como Coordinador académico:

1. En Planes de estudio, crear un plan para `DEMO-TI` con el curso `DEMO-TI101` en el nivel 1, y otro para `DEMO-ISW` con `DEMO-ISW101` en el nivel 1.
2. Llevar los Borradores de `DEMO-TI` y `DEMO-ISW` a **Publicado** con el flujo de HU13: enviar a revisión, aprobar y publicar.

Como cada carrera DEMO tiene un solo curso, en Render la separación se comprueba entre carreras. La separación entre niveles de una misma carrera la cubren las pruebas automáticas.

| Caso | Pasos | Resultado esperado | Estado |
|---|---|---|---|
| QA-153-01 · Alta de ficha | Como Administrador, crear `qa.est.ti` con rol Estudiante. En la lista, pulsar **Ficha**, elegir `DEMO-TI`, nivel 1, y guardar. | La lista muestra «Tecnologías de la Información DEMO · Nivel 1». La bitácora registra `CREAR` en `ficha_estudiante`. | Pendiente |
| QA-153-02 · Nivel inexistente | En la misma ficha, guardar el nivel 2. | Error «El nivel 2 no existe… Niveles disponibles: 1.». La ficha no cambia. | Pendiente |
| QA-153-03 · Pantalla | Entrar como `qa.est.ti` y abrir Mi horario, en escritorio y en móvil (360 px). | Se ven la carrera y el nivel fijos, sin selectores de carrera ni de nivel. Solo aparece *Fundamentos de TI*. | Pendiente |
| QA-153-04 · URL manipulada | Agregar `?carrera=<id de DEMO-ISW>&nivel=1` y luego `&imprimir=1`. | Se sigue viendo solo `DEMO-TI`. | Pendiente |
| QA-153-05 · PDF | Descargar el PDF, también agregando `&carrera=<id de DEMO-ISW>` al enlace. | El PDF trae solo *Fundamentos de TI*. | Pendiente |
| QA-153-06 · API | Abrir `/api/horarios/publicado/`, luego `?carrera=<id de DEMO-ISW>`. | La primera respuesta trae `alcance` y solo asignaciones de `DEMO-TI`. La segunda responde 403. | Pendiente |
| QA-153-07 · Sin ficha | Crear `qa.est.sin` con rol Estudiante y sin ficha. Entrar y abrir Mi horario, el PDF y la API. | Aviso «Tu cuenta no tiene carrera y nivel asignados». El PDF responde 403. La API responde vacía con `motivo`. | Pendiente |
| QA-153-08 · Cambio de carrera | Como Administrador, cambiar la ficha de `qa.est.ti` a `DEMO-ISW`, nivel 1. Volver a entrar como el estudiante. | Solo se ve *Programación DEMO*. La bitácora registra `MODIFICAR` con el antes y el después. | Pendiente |
| QA-153-09 · Estudiante y Docente | Asignar a `qa.est.ti` también el rol Docente. Repetir la consulta de pantalla, impresión, PDF y API con y sin filtro. | Se mantiene la carrera y el nivel actuales de la ficha en las cuatro salidas. La API responde 403 al pedir otra carrera. | Pendiente |
| QA-153-10 · Otros roles | Entrar como Coordinador académico y como Docente. | Siguen viendo todas las carreras publicadas, igual que antes del cambio. | Pendiente |

Al terminar, desactivar las cuentas `qa.est.*`.
