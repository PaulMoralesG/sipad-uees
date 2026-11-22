# Datos semilla de SIPAD-92

El período sintético `QA-2027-1` permite probar la generación (HU10) y la detección de choques (HU11). Los datos incluyen dos carreras y planes, dos jornadas, 10 cursos, 8 docentes con habilitaciones y disponibilidad, 5 aulas, 3 laboratorios y 12 paralelos. Programación I pertenece a ambos planes. Todos los identificadores y correos de docentes son ficticios.

En una base aislada y desde `src`, ejecutar:

```bash
python manage.py migrate
python manage.py cargar_datos_qa_sipad
```

El comando agrega los registros faltantes dentro de una transacción y conserva los existentes. En una base aislada recién migrada, la salida esperada indica 10 cursos, 8 docentes, 8 recursos y 12 paralelos. Una segunda ejecución conserva los mismos conteos. Para recuperar los valores de referencia después de editar los datos del escenario, usar otra base de prueba recién migrada.

## Generación y resultado esperado

Filtrar la demanda por `QA-2027-1`. Se pueden asignar **11 de 12 paralelos** (91,7 % si la métrica se calcula por paralelos), cubriendo todas sus horas y sin choques. El paralelo **CD/C10/P01** tiene 46 estudiantes y la mayor capacidad disponible es 45. Debe quedar sin asignar y ser reportado como incidencia de capacidad, sin una asignación parcial que se contabilice como éxito.

La tabla muestra una distribución factible. El motor puede producir otra distribución válida. Los códigos de cursos y recursos llevan el prefijo `QA92-` en la base. Las filas con dos bloques cubren las horas de teoría y laboratorio. Esta referencia usa los tipos de los recursos, ya presentes en el modelo. La validación automática por tipo requerido queda sujeta a la implementación de la relación curso–tipo de aula acordada en SIPAD-52.

| Carrera, curso y paralelo | Cupo | Docente | Día | Teoría | Laboratorio |
|---|---:|---|---|---|---|
| SW/C01/P01 | 24 | 01 | Lunes | 07:00–09:00 · A25 | — |
| CD/C01/P02 | 28 | 01 | Lunes | 10:00–12:00 · A30 | — |
| SW/C02/P01 | 26 | 02 | Martes | 07:00–09:00 · A35 | 10:00–12:00 · L30 |
| SW/C02/P02 | 26 | 02 | Jueves | 07:00–09:00 · A35 | 10:00–12:00 · L30 |
| SW/C03/P01 | 22 | 03 | Martes | 07:00–08:00 · A40 | 09:00–10:00 · L25 |
| SW/C04/P01 | 44 | 04 | Viernes | 09:00–11:00 · A45 | — |
| SW/C05/P01 | 34 | 01 | Miércoles | 07:00–09:00 · A35 | — |
| CD/C06/P01 | 34 | 05 | Lunes | 13:00–15:00 · A35 | — |
| CD/C07/P01 | 20 | 06 | Martes | 13:00–14:00 · A25 | 15:00–17:00 · L20 |
| CD/C08/P01 | 29 | 07 | Miércoles | 13:00–15:00 · A30 | — |
| CD/C09/P01 | 25 | 08 | Jueves | 13:00–15:00 · A30 | 16:00–18:00 · L25 |

## Escenarios para detección de choques

Aplicar cada variante por separado a una copia del horario de referencia, cuando se disponga de la función de detección. El comando carga los datos de entrada. Los horarios y bloques se construyen durante la prueba.

| Variante | Cambio de prueba | Resultado |
|---|---|---|
| Docente entre carreras | Mover CD/C01/P02 a lunes 08:00–10:00, conservando docente 01 y aula A30. | Choque de docente con SW/C01/P01. |
| Aula | Mover SW/C03/P01 de teoría a A35 el martes 07:00–08:00. | Choque de aula con SW/C02/P01. |
| Paralelo | Añadir un bloque sintético de SW/C05/P01 el miércoles 08:00–09:00 con docente 04 y aula A40. | Choque de paralelo con su bloque original, con otro docente y aula. |
| Límite contiguo | Para el detector de choques, comparar 07:00–09:00 y 09:00–11:00 del mismo recurso. | Los intervalos contiguos no se solapan. La regla de pausa se evalúa por separado. |
