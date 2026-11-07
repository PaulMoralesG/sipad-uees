# Guía UML para los diagramas de SIPAD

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

## Coherencia entre artefactos

- Los nombres de clases y atributos deben coincidir con el **modelo de dominio**, el **modelo E-R** y el **diccionario de datos** (SIPAD-55).
- Si cambias un nombre en un diagrama, avisa en el grupo y actualiza los demás.
- Cada diagrama lleva en el documento: **Figura N** (negrita), título en cursiva, imagen y la *Nota.* con la leyenda de notación (APA 7).

## Entrega

1. Exporta el diagrama en PNG legible (mínimo 1600 px de ancho).
2. Súbelo en tu rama `feature/SIPAD-XX-...` dentro de `docs/sprintN/`.
3. Abre el Pull Request hacia `develop` y enlázalo en tu tarea de Jira.
