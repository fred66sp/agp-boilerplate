# AGP-Boilerplate

Kit de arranque de proyectos con el sistema y la metodología de desarrollo AGP: la fuente
canónica de los ficheros comunes a todo repositorio y el materializador que crea un
proyecto nuevo completo en un solo comando, con su tablero de tareas, su memoria de sesión
y las capas de Go y TypeScript.

> Este README está en español porque el resto del proyecto lo está. Salvo los mensajes de
> commit, que van en inglés.

## Qué genera

El materializador copia la capa base y las capas de stack pedidas, inicializa el
repositorio Git (`main`, sin commits) e instala las herramientas del sistema:

- **Base**: `AGENTS.md` enrutador, `CONTRIBUTING.md` con la política Git, `README.md`,
  `CHANGELOG.md`, `LICENSE` MIT, `llms.txt`, `.gitattributes`, `.gitignore`, `.llmignore`,
  `.doc-inventory-ignore`, `opencode.jsonc`, `.pi/` (agente de delegación del tablero),
  `.opencode/commands/`, `serve.sh`, `serve-web.sh`, `scripts/verify.sh` y el esqueleto de
  `docs/` (`PRD.md`, `architecture.md`, `contracts.md`, `development.md`,
  `known-risks.md`, `decisions/README.md`, `web/index.html`).
- **Generado por las herramientas, no copiado**: `.tasks-ai/` (con `tasks-ai init`),
  `.agent-memory/memory.db` (con el `init.sh` de ACM) y `docs/decisions/README.md` (con
  `tasks-ai adr export`).
- **Capa Go**: `go.mod`, `cmd/<slug>/main.go` con su prueba, `.golangci.yml`, `Makefile`,
  `scripts/verify-go.sh` y los workflows `tests.yml`, `lint.yml` y `security.yml`.
- **Capa TypeScript**: `package.json`, `tsconfig.json`, `biome.json`, `vite.config.ts`,
  `index.html`, `src/` con una función pura y su prueba, `scripts/verify-ts.sh` y el
  workflow `validate.yml`.

## Requisitos

- Python 3, Git, Bash y `sqlite3` (lo necesita el `init.sh` de ACM).
- El binario de `tasks-ai` (0.2.0): se resuelve por `--tasks-ai-bin`, `TASKS_AI_BIN`,
  `~/.local/bin/tasks-ai`, `~/PROJECTS/tasks-ai/.tasks-ai/bin/tasks-ai` o el `PATH`.
- El `init.sh` de ACM: se resuelve por `--acm-init`, `ACM_INIT` o
  `~/PROJECTS/Agent-Continuity-Memory/init.sh`.
- Go 1.27 solo si se pide la capa Go; Node y npm solo si se pide la capa TypeScript.

## Uso

```bash
python3 scripts/bootstrap.py /ruta/del/proyecto \
  --name "Nombre del producto" \
  --stack go --stack ts \
  [--prefix tk] \
  [--module github.com/fred66sp/<slug>] \
  [--person "Alfredo González P."] \
  [--port 8890] \
  [--description "Descripción de una frase"] \
  [--tasks-ai-bin <ruta>] \
  [--acm-init <ruta>] \
  [--no-install] \
  [--dry-run] \
  [--json]
```

- El slug sale del nombre de la carpeta destino: minúsculas, números y guiones.
- `--stack` es repetible (o `--stack go,ts`). Sin `--stack` solo se crea la base.
- El destino debe no existir o estar vacío; nunca se sobrescribe.
- `--dry-run` ejecuta las comprobaciones previas e imprime el plan sin escribir nada.
- `--no-install` omite `npm install` en la capa TypeScript (tampoco se crea
  `package-lock.json`).
- El proyecto se construye en un directorio temporal junto al destino y se publica con un
  rename atómico solo si todo termina bien.
- No se crea ningún commit: el repositorio queda en `main` con los ficheros sin preparar.
- Códigos de salida: `0` éxito, `1` fallo operativo, `2` uso inválido.
- Por defecto, la capa TypeScript ejecuta `npm install` para dejar el `package-lock.json`.

Ejemplo:

```bash
python3 scripts/bootstrap.py ~/PROJECTS/mi-producto \
  --name "Mi Producto" \
  --stack go --stack ts \
  --prefix mp \
  --port 8894
cd ~/PROJECTS/mi-producto
./scripts/verify.sh
```

## Marcadores

| Marcador | Valor |
|---|---|
| `{{PROJECT_NAME}}` | `--name` |
| `{{PROJECT_SLUG}}` | nombre de la carpeta destino |
| `{{PROJECT_DESCRIPTION}}` | `--description` |
| `{{MODULE}}` | `--module` (por defecto `github.com/fred66sp/<slug>`) |
| `{{PREFIX}}` | `--prefix` (por defecto `tk`) |
| `{{PERSON}}` | `--person` (por defecto `Alfredo González P.`) |
| `{{YEAR}}` | año en curso |
| `{{PORT}}` | `--port` (por defecto 8890) |

Si queda algún marcador sin sustituir, el materializador falla y no publica nada.

## Comprobar el boletín

```bash
./scripts/verify.sh
```

Ejecuta la batería completa: comprobación de sintaxis, que no hay ficheros de `template/`
ignorados por Git y `tests/bootstrap_test.py`. La batería crea proyectos temporales con
cada combinación de capas y comprueba el tablero, la memoria ACM, los marcadores, el
rechazo de destinos ocupados y las puertas Go y TypeScript.

## Documentación

| Documento | Qué escribe |
|---|---|
| [`AGENTS.md`](AGENTS.md) | Mapa de navegación a las fuentes canónicas |
| [`CONTRIBUTING.md`](CONTRIBUTING.md) | Política Git: ramas, commits, verificación e integración |
| [`CHANGELOG.md`](CHANGELOG.md) | Cambios por versión |
| [`docs/PRD.md`](docs/PRD.md) | Requisitos, alcance y criterios de aceptación de este boletín |
| [`docs/architecture.md`](docs/architecture.md) | Estructura del repositorio y flujo del materializador |
| [`docs/development.md`](docs/development.md) | Cómo se trabaja, se prueba y se mantiene el boletín |
| [`docs/decisions/README.md`](docs/decisions/README.md) | ADR exportados del tablero |

## Licencia

Distribuido bajo la licencia [MIT](LICENSE).
