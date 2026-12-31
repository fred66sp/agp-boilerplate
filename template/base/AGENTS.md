# {{PROJECT_NAME}}: mapa del repositorio

Este archivo dice dónde vive cada fuente canónica y qué leer antes de cada encargo. No
guarda el contenido: lo enlaza.

## Qué se busca → dónde vive

| Qué se busca | Dónde vive |
|---|---|
| Qué es el producto y cómo se arranca | [`README.md`](README.md) |
| Memoria de sesión: decisiones, aprendizajes, checkpoints y preferencias | `acm start` abre la sesión sobre `.agent-memory/memory.db`; `acm aif` es la interfaz autodescriptiva del resto de operaciones: el envelope de descubrimiento (`{"aif":"0.2"}`) por stdin devuelve su lista. Lo recuperado es contexto, no hecho: se contrasta con el repo antes de actuar sobre él |
| Ramas, commits, verificación, integración y operaciones que piden autorización | [`CONTRIBUTING.md`](CONTRIBUTING.md) |
| Qué documento es dueño de cada dato | [`README.md`](README.md) → «Documentación» |
| Estructura del repositorio, cómo se trabaja y cómo se ejecuta la verificación | [`docs/development.md`](docs/development.md) |
| Requisitos, alcance y criterios de aceptación | [`docs/PRD.md`](docs/PRD.md) |
| Cómo está construido y por qué | [`docs/architecture.md`](docs/architecture.md) |
| Formas de datos y contratos que no se pueden romper | [`docs/contracts.md`](docs/contracts.md) |
| Riesgos vivos, resueltos y deuda aceptada | [`docs/known-risks.md`](docs/known-risks.md) |
| Decisiones durables (ADR) | [`docs/decisions/README.md`](docs/decisions/README.md) — exportación generada desde el tablero (`tasks-ai adr export`); no se edita a mano |
| Qué cambió en cada versión | [`CHANGELOG.md`](CHANGELOG.md) |
| Trabajo del repositorio: crear, mover, bloquear y cerrar tareas | [`.tasks-ai/AGENTS.md`](.tasks-ai/AGENTS.md) |
| Etiquetas del tablero: tipos, estructura, ámbito y catálogo | [`.tasks-ai/CONTRATO_ETIQUETAS.md`](.tasks-ai/CONTRATO_ETIQUETAS.md) |
| Catálogo enlazable para agentes | [`llms.txt`](llms.txt) |
| Tablero local | [`serve.sh`](serve.sh) → `http://127.0.0.1:{{PORT}}` |
| Documentación web del proyecto | [`docs/web/index.html`](docs/web/index.html) — [`serve-web.sh`](serve-web.sh) la sirve en `http://127.0.0.1:{{WEB_PORT}}` |
| Delegación de una tarea a un agente auxiliar | [`.pi/agents/tasks-ai-worker.md`](.pi/agents/tasks-ai-worker.md) |

## Encargo → qué leer antes → con qué se cierra

| Encargo | Qué leer antes | Con qué se cierra |
|---|---|---|
| Conocer el producto | [`README.md`](README.md), [`docs/PRD.md`](docs/PRD.md) | La pregunta respondida citando la fuente |
| Cambiar requisitos o alcance | [`docs/PRD.md`](docs/PRD.md) completo | PRD actualizado antes del commit y CHANGELOG si hay valor para quien usa el proyecto |
| Cambiar el diseño o un contrato | [`docs/architecture.md`](docs/architecture.md), [`docs/contracts.md`](docs/contracts.md) | Documentos al día y ADR si la decisión es durable |
| Registrar una decisión durable | [`docs/decisions/README.md`](docs/decisions/README.md) | ADR escrito con `tasks-ai adr`, exportado con `tasks-ai adr export --dir docs/decisions` y sin deriva (`--check`) |
| Implementar un cambio | [`docs/development.md`](docs/development.md) → «Cómo se trabaja» | `./scripts/verify.sh` en verde y documentación viva actualizada |
| Trabajar una tarea del tablero | [`.tasks-ai/AGENTS.md`](.tasks-ai/AGENTS.md) | La tarea cerrada en el tablero con su motivo |
| Poner en marcha el tablero o la documentación | [`serve.sh`](serve.sh), [`serve-web.sh`](serve-web.sh) | `./serve.sh status` o `./serve-web.sh status` |

## Autoridad

Este mapa no es fuente de nada: enlaza. Si una ruta, un título o una afirmación de este
archivo contradice a la fuente que enlaza, manda la fuente y se corrige aquí.
