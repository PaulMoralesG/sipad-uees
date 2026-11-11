# Guía UML y de wireframes de SIPAD

Todos los diagramas del proyecto (Documento Visión y documentos de cada Sprint) siguen la notación UML revisada en tutoría. Antes de subir un diagrama, revisa esta lista.

## Modelo de dominio (Sprint 1)

- Solo conceptos del negocio: nombre de la clase y sus atributos principales (sin métodos ni tipos).
- Cada asociación lleva **un nombre** (verbo: *tiene*, *dicta*, *genera*…).
- **Multiplicidad en ambos extremos**: `1`, `0..1`, `0..*`, `1..*`.
- Composición (rombo relleno ◆) y agregación (rombo vacío ◇) donde corresponda.
- Archivo: `docs/sprint1/modelo_dominio.png`.

## Diagrama de clases (Sprint 2)

- Se elabora en **draw.io** (como el ejemplo de clase) y se suben al repo el archivo `.drawio` y el PNG exportado.
- Cada clase tiene **tres compartimentos**: nombre, atributos y métodos (al menos un método por clase).
- Las clases catálogo (Jornada, TipoUso, Rol) van como clases propias relacionadas por su id.
- Se usa una sola notación de cardinalidad en todo el diagrama: `1`, `0..*`, `1..*`.

| Elemento | Qué debe tener | Ejemplo en SIPAD |
| --- | --- | --- |
| Nombre | Sustantivo en singular, mayúscula inicial | `Docente`, `Horario` |
| Atributos | Visibilidad + nombre + tipo | `- cedula: String` |
| Métodos | Visibilidad + nombre(parámetros): retorno | `+ aprobar(): void` |
| Visibilidad | `+` público, `-` privado, `#` protegido | atributos privados, métodos públicos |
| Multiplicidad | En ambos extremos de cada relación | `Docente 1 —— 0..* AsignacionHorario` |
| Asociación | Línea con nombre | Docente *dicta* AsignacionHorario |
| Agregación ◇ | La parte existe sin el todo | PlanEstudio ◇— Curso |
| Composición ◆ | La parte no existe sin el todo | Horario ◆— AsignacionHorario; Demanda ◆— Paralelo |
| Herencia △ | Clase hija → clase padre | Coordinador, Director, Docente → `Usuario` |
| Dependencia (- - ->) | Una clase usa a otra temporalmente | MotorGeneracion - - -> DisponibilidadDocente |
| Clase asociación | Relación muchos a muchos con datos propios | `DocenteCurso`, `PlanEstudioCurso` |
| Paquetes | Agrupar clases por módulo | Seguridad, Académico, Planificación, Reportes |

## Wireframes de pantallas (Sprint 2)

Bocetos de baja fidelidad de cada pantalla, antes de programar (la programación inicia en el Sprint 3).

- Herramienta: **Balsamiq** o **draw.io** (formas *Mockups*).
- Cada HU tiene su wireframe en **versión web y móvil**, usando la plantilla base de SIPAD-48 (cabecera, menú, colores UEES).
- Debe reflejar los criterios de aceptación de la HU (campos, botones, mensajes de error).
- Archivos: `docs/sprint2/wireframes/HU0X_web.png`, `HU0X_movil.png` y el archivo editable (`.bmpr` o `.drawio`).
- Lo aprueba el PO (Edwin) y lo revisa QA (Alejandro) en el Pull Request.
- Los wireframes aprobados (web y móvil de cada HU, con la guía de estilo) se incluyen completos en el **Documento Visión** del Sprint 2 (sección 8.7).
- El **Acta de Constitución** (SIPAD-45) es un documento aparte, con su propio índice y solo lo que ve el cliente; ahí van únicamente las pantallas principales en su sección de prototipo. El detalle técnico se queda en el Documento Visión.
- **Fechas:** guía de estilo y plantilla base el 09/11; wireframes y diagrama de clases el 12/11; revisión PO/QA el 13/11; **presentación en la tutoría del sábado 14/11**.

| HU | Pantalla | Responsable |
| --- | --- | --- |
| HU01 | Iniciar sesión | Christian Cela |
| HU02 | Usuarios y roles | Christian Cela |
| HU03 | Estructura institucional | Cristian Mejía |
| HU04 | Planes de estudio y cursos | Cristian Mejía |
| HU05 | Período y jornadas | Steven |
| HU06 | Docentes | Edwin |
| — | Plantilla base, calendario y consulta de horarios (SIPAD-48) | Steven |

## Guía de estilo de interfaz

Todo lo que se define en los wireframes es un **compromiso**: la docente lo verificará en el sistema programado (semanas 5 a 8). Por eso se eligen reglas simples, iguales en todas las pantallas y fáciles de implementar con Bootstrap.

| Elemento | Regla |
| --- | --- |
| Colores | Vino UEES `#791632` (principal), blanco (fondo), verde (éxito), rojo (error/alerta) |
| Botones | Misma forma y tamaño en todo el sistema; acción principal a la derecha (Guardar), secundaria a la izquierda (Cancelar) |
| Ventanas modales | Se cierran con la X, con Cancelar o con clic fuera; en todos los casos **no se guarda nada** |
| Eliminar | Siempre pide confirmación |
| Mensajes | Éxito en verde, error en rojo, debajo del campo o en la parte superior |
| Navegación | Menú lateral igual en todas las páginas; en móvil, menú hamburguesa |

La define Steven en SIPAD-48 y todos la usan en sus wireframes. Cualquier cambio se acuerda en el grupo antes de aplicarlo.

## Coherencia entre artefactos

- Los nombres de clases y atributos deben coincidir con el **modelo de dominio**, el **modelo E-R** y el **diccionario de datos** (SIPAD-55).
- Si cambias un nombre en un diagrama, avisa en el grupo y actualiza los demás.
- Cada diagrama lleva en el documento: **Figura N** (negrita), título en cursiva, imagen y la *Nota.* con la leyenda de notación (APA 7).

## Entrega

1. Exporta el diagrama en PNG legible (mínimo 1600 px de ancho).
2. Súbelo en tu rama `feature/SIPAD-XX-...` dentro de `docs/sprintN/`.
3. Abre el Pull Request hacia `develop` y enlázalo en tu tarea de Jira.
