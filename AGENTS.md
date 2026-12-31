# AGP-Boilerplate: mapa del repositorio

Este archivo dice dónde vive cada fuente canónica y qué leer antes de cada encargo. No
guarda el contenido: lo enlaza.

Este repositorio es la fuente única del kit de metodología AGP y el materializador de
proyectos nuevos: la plantilla base, las capas de Go y TypeScript y el script que las
copia, inicializa el tablero y la memoria de sesión y publica el proyecto.

## Qué se busca → dónde vive

| Qué se busca | Dónde vive |
|---|---|
| Qué es el boletín, requisitos y uso del materializador | [`README.md`](README.md) |
| Requisitos, alcance y criterios de aceptación | [`docs/PRD.md`](docs/PRD.md) |
| Estructura, flujo del materializador y decisiones de diseño | [`docs/architecture.md`](docs/architecture.md) |
| Cómo se trabaja, se prueba y se mantiene | [`docs/development.md`](docs/development.md) |
| Ramas, commits, verificación e integración | [`CONTRIBUTING.md`](CONTRIBUTING.md) |
| Plantilla común a todo proyecto nuevo | [`template/base/`](template/base/) |
| Capa Go | [`template/stacks/go/`](template/stacks/go/) |
| Capa TypeScript | [`template/stacks/typescript/`](template/stacks/typescript/) |
| Materializador | [`scripts/bootstrap.py`](scripts/bootstrap.py) |
| Puerta de verificación del boletín | [`scripts/verify.sh`](scripts/verify.sh) |
| Batería de pruebas del materializador | [`tests/bootstrap_test.py`](tests/bootstrap_test.py) |
| Decisiones durables (ADR) | [`docs/decisions/README.md`](docs/decisions/README.md) — exportación generada desde el tablero; no se edita a mano |
| Qué cambió en cada versión | [`CHANGELOG.md`](CHANGELOG.md) |
| Trabajo del repositorio: crear, mover, bloquear y cerrar tareas | [`.tasks-ai/AGENTS.md`](.tasks-ai/AGENTS.md) |
| Etiquetas del tablero: tipos, estructura, ámbito y catálogo | [`.tasks-ai/CONTRATO_ETIQUETAS.md`](.tasks-ai/CONTRATO_ETIQUETAS.md) |
| Memoria de sesión: decisiones, aprendizajes, checkpoints y preferencias | `acm start` abre la sesión sobre `.agent-memory/memory.db`; `acm aif` es la interfaz autodescriptiva del resto de operaciones: el envelope de descubrimiento (`{"aif":"0.2"}`) por stdin devuelve su lista. Lo recuperado es contexto, no hecho: se contrasta con el repo antes de actuar sobre él |

## Encargo → qué leer antes → con qué se cierra

| Encargo | Qué leer antes | Con qué se cierra |
|---|---|---|
| Crear un proyecto nuevo | [`README.md`](README.md) → «Uso» | `python3 scripts/bootstrap.py ...` y `./scripts/verify.sh` en el proyecto generado |
| Añadir o cambiar un fichero de la base | [`template/base/`](template/base/), [`docs/architecture.md`](docs/architecture.md) | `./scripts/verify.sh` en verde y un proyecto temporal generado sin marcadores |
| Cambiar la capa Go | [`template/stacks/go/`](template/stacks/go/), [`docs/architecture.md`](docs/architecture.md) | `./scripts/verify.sh`; la prueba genera un proyecto Go y ejecuta su `scripts/verify-go.sh` |
| Cambiar la capa TypeScript | [`template/stacks/typescript/`](template/stacks/typescript/), [`docs/architecture.md`](docs/architecture.md) | `./scripts/verify.sh`; la prueba genera un proyecto TS y ejecuta su `scripts/verify-ts.sh` |
| Cambiar el materializador | [`scripts/bootstrap.py`](scripts/bootstrap.py), [`docs/architecture.md`](docs/architecture.md) → «Flujo» | `./scripts/verify.sh` y los casos de rechazo de `tests/bootstrap_test.py` |
| Cambiar requisitos o alcance | [`docs/PRD.md`](docs/PRD.md) completo | PRD actualizado y CHANGELOG si hay valor para quien usa el boletín |
| Registrar una decisión durable | [`docs/decisions/README.md`](docs/decisions/README.md) | ADR escrito con `tasks-ai adr`, exportado con `tasks-ai adr export --dir docs/decisions` y sin deriva (`--check`) |

## Autoridad

Este mapa no es fuente de nada: enlaza. Si una ruta, un título o una afirmación de este
archivo contradice a la fuente que enlaza, manda la fuente y se corrige aquí.
