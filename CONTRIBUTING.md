# Cómo trabajamos con Git – Equipo Scrum 3

Cada historia de usuario se programa en **su propia rama** y entra a `develop` solo mediante un **Pull Request** revisado. Así Jira y GitHub registran quién hizo cada parte (la profesora lo revisa).

> 🎥 **Videos cortos (1 min):** [cómo crear tu rama feature y abrir el PR](docs/guias/video_ramas_feature.mp4) · [cómo mover tu tarea en Jira](docs/guias/video_jira.mp4) · [cómo subir documentos](docs/guias/video_documentos.mp4) · [cómo activar los avisos de GitHub](docs/guias/video_notificaciones_github.mp4)

## Ramas

| Rama | Para qué | Quién sube |
| --- | --- | --- |
| `main` | Versión entregada: **no se trabaja ni se integra código aquí**. Solo se actualiza desde `develop` al cierre de cada Sprint | Solo Paúl (Scrum Master) |
| `develop` | Integración del trabajo del Sprint | Solo vía Pull Request |
| `feature/SIPAD-XX-descripcion` | Tu historia de usuario | Tú |

**La clave de Jira (`SIPAD-XX`) va siempre en el nombre de la rama.** Así la rama aparece sola dentro de la historia en Jira. La forma más fácil: abre tu historia en Jira → botón **Crear rama**.

**Nombre de la rama:** empieza con `feature/`, lleva la clave de Jira y una descripción corta **sin tildes, sin ñ, sin espacios y sin guiones largos (–)**: solo letras minúsculas, números y guiones normales (`-`). Si creas la rama desde Jira, **edita el nombre antes de confirmar**, porque Jira copia el título de la tarea con sus tildes y GitHub lo marca con el aviso de "caracteres ocultos".

| ✅ Correcto | ❌ Evitar |
| --- | --- |
| `feature/SIPAD-20-revisar-hu11-hu20` | `SIPAD-20-Revisar-historias-HU11–HU20-y-criterios-de-aceptación` |
| `feature/SIPAD-23-login` | `feature/SIPAD-23 Iniciar sesión` |

## Paso a paso

```bash
# 1. Clonar (solo la primera vez)
git clone https://github.com/PaulMoralesG/sipad-uees.git
cd sipad-uees

# 2. Partir siempre de develop actualizado
git checkout develop
git pull

# 3. Crear tu rama con la clave de tu historia
git checkout -b feature/SIPAD-23-login

# 4. Trabajar y guardar cambios (la clave al inicio del mensaje)
git add .
git commit -m "SIPAD-23 crea formulario de login"
git push -u origin feature/SIPAD-23-login
```

5. En GitHub abre un **Pull Request** de tu rama hacia `develop`, con título `SIPAD-23 Iniciar sesión`.
6. **Alejandro** (QA) lo prueba y comenta; **Paúl** lo aprueba e integra. Si el PR es de Alejandro, lo revisa Paúl.
7. En Jira mueve tu historia: **En curso** al crear la rama → **In Review** al abrir el PR → **Listo** al integrarse.

## Reglas

- Nunca subas directo a `main` ni a `develop`. Todo el trabajo se hace en tu rama `feature/SIPAD-XX-...` creada desde `develop`, y el PR siempre va hacia `develop` (revisa que diga **base: develop**, nunca `main`).
- Un Pull Request = una historia.
- Commits pequeños y frecuentes, cada uno con la clave `SIPAD-XX`.
- No subas contraseñas, `.env` ni archivos de la base de datos local.
- Dudas en el grupo de WhatsApp; avances siempre en Jira y GitHub.
- Los diagramas siguen la notación UML de la [Guía UML](docs/guia_uml.md) (visibilidad, tipos, multiplicidades, nombres de asociación y tipo de relación).
