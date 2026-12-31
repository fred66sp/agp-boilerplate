# Arquitectura de AGP-Boilerplate

Cómo está construido el boletín y por qué. Los requisitos están en [`PRD.md`](PRD.md).

## 1. Vista general

```text
AGP-Boilerplate/
├── scripts/bootstrap.py          materializador (Python 3, stdlib)
├── tests/bootstrap_test.py       batería del materializador
├── scripts/verify.sh             puerta del propio boletín
├── template/
│   ├── base/                     ficheros comunes a todo proyecto
│   └── stacks/
│       ├── go/                   capa Go opcional
│       └── typescript/           capa TypeScript opcional
└── docs/                         documentación del propio boletín
```

El repositorio no es un proyecto de producto: es la fuente de la plantilla. Su
`AGENTS.md`, `CONTRIBUTING.md` y `docs/` describen el boletín; lo que se copia a un
proyecto nuevo vive exclusivamente bajo `template/`.

## 2. Flujo del materializador

`scripts/bootstrap.py` ejecuta, en este orden:

1. **Validación**: slug de la carpeta destino (`^[a-z0-9][a-z0-9-]*$`), nombre y
   descripción no vacíos, prefijo (`^[A-Za-z0-9][A-Za-z0-9_-]{0,31}$`), puerto
   `1..65535`, y destino inexistente o vacío.
2. **Preflight**: plantillas presentes; `git`, `bash`; binario `tasks-ai`; ACM por
   `acm` (preferente) o `init.sh` (alternativa, que además exige `sqlite3`); `codegraph`
   opcional (`--codegraph-bin`, `CODEGRAPH_BIN`, `~/.local/bin/codegraph` o PATH); `go`
   si hay capa Go; `npm` si hay capa TypeScript y no se pasa `--no-install`.
3. **Simulación**: con `--dry-run` termina aquí imprimiendo el plan y las rutas que
   generaría, sin escribir.
4. **Construcción en un temporal**: crea `.bootstrap-<slug>-XXXX/<slug>` junto al
   destino, copia `template/base/` y las capas pedidas sustituyendo los marcadores en
   rutas y contenido, y escribe `.tasks-ai/settings.json` con prefijo, persona, puerto y
   base.
5. **Inicialización Git**: `git init -b main` dentro del temporal. Es obligatorio antes
   de `tasks-ai init`: `install.Root` (`tasks-ai/internal/install/install.go`) sube hasta
   el `.git` más cercano y, sin `.git` propio, el tablero se instalaría en un
   repositorio ancestro (el directorio personal, por ejemplo).
6. **Tablero y ADR**: `tasks-ai init --prefix <prefijo>` (crea `.tasks-ai/AGENTS.md`,
   `CONTRATO_ETIQUETAS.md`, `VERSION`, `bin/tasks-ai` y la base) y
   `tasks-ai adr export --dir docs/decisions` (regenera el índice con la versión
   instalada).
7. **Memoria ACM**: `ACM_HOME=<temporal> acm init` (o `bash <init.sh>` si se pasó
   `--acm-init` o no hay `acm`) crea `.agent-memory/memory.db` con el esquema y los
   metadatos de ACM; el `project_name` de la base es el nombre de la carpeta (`<slug>`),
   por eso el temporal interno se llama igual que el destino.
8. **Capas**: `go mod init <módulo>` si hay Go; `npm install --no-audit --no-fund` si
   hay TypeScript y no se pasó `--no-install`.
9. **Índice codegraph**: si hay binario `codegraph` y no se pasó `--no-codegraph`, ejecuta
   `codegraph init --yes .` en el temporal. Si no está disponible, añade un aviso a stderr y
   continúa: `.codegraph/` es estado local e ignorado por `.gitignore`.
10. **Comprobación final**: si queda algún `{{` en un fichero de texto, falla y limpia.
11. **Publicación**: si el destino existía vacío se retira; se renombra el directorio de
    etapa al destino (rename atómico) y se retira el temporal.
12. **Limpieza**: cualquier excepción borra el temporal y deja el sistema intacto.

## 3. Capas y responsabilidades

### Base (`template/base/`)

| Fichero | Responsabilidad |
|---|---|
| `AGENTS.md` | Mapa de fuentes canónicas del proyecto nuevo; incluye la redacción de ACM 0.2.0 (sin montaje `db-ai`) |
| `CONTRIBUTING.md` | Política Git y verificación (`./scripts/verify.sh`) |
| `README.md`, `CHANGELOG.md`, `LICENSE`, `llms.txt` | Presentación, historial, licencia y catálogo para agentes |
| `.gitattributes`, `.gitignore`, `llmignore` | LF en todo texto; estado local fuera de Git (incluido `.codegraph/`); `.llmignore` materializado como `.llmignore` |
| `.doc-inventory-ignore` | Excluye del inventario documental el estado local y la exportación de ADR |
| `opencode.jsonc`, `.pi/settings.json`, `.pi/agents/tasks-ai-worker.md`, `.opencode/commands/session-acm-start.md` | Integración del arnés y del agente de delegación |
| `serve.sh`, `serve-web.sh` | Servidores en segundo plano con pid y registro en `.run/`; el del tablero usa `.tasks-ai/bin/tasks-ai` ya instalado |
| `scripts/verify.sh` | Despacha a `scripts/verify-go.sh` y `scripts/verify-ts.sh` si existen |
| `docs/*` | Esqueletos de `PRD.md`, `architecture.md`, `contracts.md`, `development.md`, `known-risks.md`, `decisions/README.md` y `web/index.html` |

### Capa Go (`template/stacks/go/`)

- `go.mod` lo crea `go mod init` con el módulo pedido (por defecto
  `github.com/fred66sp/<slug>`).
- `cmd/{{PROJECT_SLUG}}/main.go` y `main_test.go`: punto de entrada mínimo con una
  función testeable.
- `.golangci.yml`: configuración v2 con los linters del sistema (origen: `tasks-ai`).
- `Makefile`: `help`, `verify`, `test`, `test-race`, `coverage`, `lint`, `lint-fix`, `fmt`,
  `clean`.
- `scripts/verify-go.sh`: `gofmt -l .`, `go build ./...`, `go test ./...`, `go vet ./...`
  y `golangci-lint run ./...` si está instalado.
- `.github/workflows/tests.yml`, `lint.yml`, `security.yml`: pruebas con `-race` y
  `-shuffle=on`, suelo de cobertura (`MIN_COVERAGE: "0"`), `go vet`, golangci-lint
  `v2.15.0` y `govulncheck`.

### Capa TypeScript (`template/stacks/typescript/`)

- `package.json`: scripts `dev`, `build`, `preview`, `typecheck`, `lint`, `format`, `test`;
  dependencias fijadas `typescript 7.1.2`, `vite 8.4.6`, `vitest 5.1.2`,
  `@biomejs/biome 2.6.12`. Biome es el linter y formateador del stack (`lint` ejecuta
  `biome check .` y `format`, `biome check --write .`).
- `tsconfig.json` estricto (`strict`, `noUncheckedIndexedAccess`,
  `exactOptionalPropertyTypes`), `vite.config.ts` con la configuración de Vitest y
  `biome.json` para formato y lint.
- `src/greet.ts` (lógica pura) y `src/greet.test.ts` (prueba en entorno `node`), separados
  de `src/main.ts` (arranque DOM): importar un módulo con efectos DOM desde una prueba en
  `node` falla con `document is not defined`.
- `scripts/verify-ts.sh`: exige `node_modules`, ejecuta `typecheck`, `lint`, `test` y
  `build`.
- `.github/workflows/validate.yml`: Node 24, `npm ci` y la puerta TypeScript.

## 4. Marcadores

`{{PROJECT_NAME}}`, `{{PROJECT_SLUG}}`, `{{PROJECT_DESCRIPTION}}`, `{{MODULE}}`,
`{{PREFIX}}`, `{{PERSON}}`, `{{YEAR}}`, `{{PORT}}` y `{{WEB_PORT}}`. Se sustituyen en
nombres de fichero y carpeta y en el contenido de los ficheros de texto. Un marcador
desconocido en la plantilla es un error operativo.

## 5. De qué decisión sale cada pieza

- Python 3 para el materializador: ya es requisito de `serve-web.sh` y de las puertas del
  sistema (`verify-go.py`, `verify-ts.py`, `doc-inventory.py`), y resuelve sin trampas la
  sustitución, el JSON, los permisos y el rename atómico.
- El tablero, la memoria y los ADR se generan con sus propias herramientas para no
  congelar una versión falsa de sus contratos: `tasks-ai init`, `acm init` (con caída a
  `init.sh` si no hay binario `acm`) y `tasks-ai adr export`.
- Las capas de stack se separan de la base para que un proyecto Go, TypeScript o mixto
  reciba solo lo que necesita.
- codegraph se inicializa por defecto, pero es opcional: si el binario falta se avisa y el
  proyecto sigue siendo válido; `.codegraph/` queda fuera de Git y se puede regenerar en
  cualquier momento con `codegraph init`.
