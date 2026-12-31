# PRD del producto AGP-Boilerplate

| Campo | Valor |
|---|---|
| Producto | AGP-Boilerplate |
| Autor | Alfredo González P. |
| Misión del documento | Lo que el boletín debe cumplir: propósito, usuarios, alcance, requisitos y criterios de aceptación |
| Fuentes | Sistema y metodología observados en los repositorios de `~/PROJECTS` |

Este documento describe lo que el boletín debe ser, no cómo se construye. El diseño está
en [`architecture.md`](architecture.md), las decisiones durables en
[`decisions/README.md`](decisions/README.md) y la forma de trabajar, en
[`development.md`](development.md).

## 1. Propósito

Disponer de una fuente única y versionada de todos los ficheros que necesita un proyecto
nuevo para trabajar con el sistema AGP: documentación viva, mapa para agentes, política
Git, tablero de tareas, memoria de sesión, servidores locales y puertas de verificación;
y de un materializador que crea el proyecto completo sin copiar ficheros entre
repositorios.

Hasta ahora cada repositorio repetía a mano `.gitattributes`, `.gitignore`, `.llmignore`,
`AGENTS.md`, `CONTRIBUTING.md`, etc., con divergencias entre ellos. Este boletín elimina
esa copia manual.

## 2. Usuarios y escenarios

- **La persona propietaria** que arranca un producto nuevo: pide un proyecto con la base y
  las capas Go y TypeScript y recibe la carpeta lista para trabajar.
- **Los agentes** que trabajan en el proyecto nuevo: leen `AGENTS.md`, el tablero en
  `.tasks-ai/` y la memoria en `.agent-memory/` según el sistema instalado.
- **Mantenedor del boletín**: cambia una plantilla o el materializador y ejecuta la
  batería para comprobar que los proyectos generados siguen cumpliendo el contrato.

## 3. Alcance aprobado

### Qué hace

- Mantiene la plantilla base y las capas opcionales de Go y TypeScript.
- Crea un proyecto nuevo con `scripts/bootstrap.py`, sustituyendo marcadores en rutas y
  contenido, inicializando Git en `main` sin crear commits.
- Inicializa el tablero con `tasks-ai init`, exporta los ADR y crea la base de ACM con
  `acm init` (o con el `init.sh` de ACM como alternativa).
- Inicializa el índice local de codegraph con `codegraph init --yes .` cuando el binario
  está disponible.
- Rechaza destinos ocupados, valida argumentos, permite `--dry-run` y devuelve código de
  salida consistente (`0` éxito, `1` fallo operativo, `2` uso inválido).
- Ejecuta una batería de pruebas que demuestra cada combinación de capas.

### Qué no hace

- No modifica repositorios existentes ni migra instalaciones ya creadas.
- No vendoriza los binarios de `tasks-ai` ni de ACM: los resuelve por ruta.
- No crea commits ni hace operaciones remotas.
- No instala las skills globales del arnés (viven en `~/.config/opencode/skills`).

## 4. Requisitos aprobados

| ID | Requisito | Criterio de aceptación |
|---|---|---|
| BOOT-01 | Materializar un proyecto con la plantilla base | Existen `AGENTS.md`, `CONTRIBUTING.md`, `README.md`, `CHANGELOG.md`, `LICENSE`, `llms.txt`, `.gitattributes`, `.gitignore`, `.llmignore`, `.doc-inventory-ignore`, `opencode.jsonc`, `.pi/`, `.opencode/commands/`, `serve.sh`, `serve-web.sh`, `scripts/verify.sh` y el árbol `docs/` |
| BOOT-02 | Añadir la capa Go con `--stack go` | Existen `go.mod` con el módulo pedido, `cmd/<slug>/main.go` y su prueba, `.golangci.yml`, `Makefile`, `scripts/verify-go.sh` y los workflows `tests.yml`, `lint.yml`, `security.yml`; `./scripts/verify-go.sh` sale 0 |
| BOOT-03 | Añadir la capa TypeScript con `--stack ts` | Existen `package.json`, `tsconfig.json`, `biome.json`, `vite.config.ts`, `index.html`, `src/` con prueba, `scripts/verify-ts.sh` y `validate.yml`; `./scripts/verify-ts.sh` sale 0 tras `npm install` |
| BOOT-04 | Combinar base + Go + TypeScript | Un proyecto con `--stack go --stack ts` contiene ambas capas y `./scripts/verify.sh` ejecuta las dos puertas y sale 0 |
| BOOT-05 | Sustituir los marcadores | Ningún fichero de texto generado contiene `{{`; los valores pedidos aparecen en `README.md`, `LICENSE`, `go.mod`, `package.json` y `.tasks-ai/settings.json` |
| BOOT-06 | Inicializar tablero, ADR y memoria | `.tasks-ai/VERSION` = `0.2.0`; `tasks-ai aif` responde a `{"aif":"0.2"}`; `docs/decisions/README.md` existe con la cabecera generada; `.agent-memory/memory.db` tiene el esquema de ACM y `project_name` = slug |
| BOOT-07 | Inicializar Git en `main` sin commits | `git branch --show-current` = `main`; `git rev-parse --verify HEAD` falla |
| BOOT-08 | Rechazar destinos no válidos | Un destino no vacío devuelve 2 sin tocar su contenido; un slug, prefijo o puerto inválido, o el mismo puerto para tablero y web, devuelve 2 sin crear nada |
| BOOT-09 | No dejar restos en los fallos | Si falta `tasks-ai` o ACM (`acm` y `init.sh`), devuelve 1, no crea el destino y no deja directorios `.bootstrap-*` |
| BOOT-10 | Simular sin escribir | `--dry-run` devuelve 0, imprime el plan e incluye las rutas de las capas pedidas, sin crear el destino ni el directorio temporal |
| BOOT-11 | Verificar el boletín | `./scripts/verify.sh` pasa la sintaxis, comprueba que no hay ficheros de `template/` ignorados por Git y ejecuta toda la batería |
| BOOT-12 | Dogfooding | El propio repositorio tiene tablero (`bp`, puerto 8894), memoria ACM, documentación raíz y puerta de verificación |
| BOOT-13 | Materializar con `acm init` | Por defecto la memoria se crea con `acm init`; con `--acm-init` o sin `acm` disponible se usa el `init.sh` de ACM. `--port` y `--web-port` (distintos) quedan sustituidos en `serve.sh`, `serve-web.sh`, `AGENTS.md` y `README.md` |
| BOOT-14 | Inicializar codegraph | Si `codegraph` está disponible, el proyecto generado tiene `.codegraph/codegraph.db` y `.codegraph/` no aparece en el estado de Git; `--no-codegraph` lo omite; si no está disponible se avisa por stderr y se continúa; `--codegraph-bin` inexistente devuelve 1 sin dejar destino ni temporales |
| BOOT-15 | Usar Biome en TypeScript | La capa TypeScript incluye `biome.json`, los scripts `lint` (`biome check .`) y `format` (`biome check --write .`), y `scripts/verify-ts.sh` ejecuta `lint` antes de `test` y `build` |

## 5. Criterios de aceptación

- `python3 scripts/bootstrap.py <destino> --name "<nombre>" --stack go --stack ts` crea un proyecto que pasa `./scripts/verify.sh` sin editar ningún fichero.
- La batería `python3 tests/bootstrap_test.py` pasa completa en una máquina con `tasks-ai`, ACM, Go y npm disponibles.
- La documentación del repositorio y la de las plantillas no tienen enlaces relativos rojos ni documentos sin título.
