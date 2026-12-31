# Desarrollo

Cómo está organizado el repositorio, cómo se trabaja en él y cómo se ejecuta el producto.

## Estructura

| Ruta | Qué es |
|---|---|
| `docs/` | La documentación del producto: requisitos, arquitectura, contratos y riesgos |
| `docs/decisions/` | La exportación generada de los ADR: un archivo por decisión durable |
| `docs/web/` | La documentación HTML: [`index.html`](web/index.html) enlaza a los documentos |
| `.tasks-ai/` | El tablero del proyecto: instrucciones, contrato de etiquetas, ajustes y versión |
| `.codegraph/` | Índice local de CodeGraph, creado al materializar el proyecto; no viaja en Git |
| `.agent-memory/` | La memoria ACM de la sesión (estado local, no viaja) |
| `.pi/` | El agente de delegación del tablero (`agents/tasks-ai-worker.md`) |
| `.opencode/` | Comandos de OpenCode del proyecto |
| `scripts/verify.sh` | La puerta única de verificación del proyecto |
| `serve.sh`, `serve-web.sh` | Servidores en segundo plano del tablero y de la documentación |

Cada stack instalado añade sus propios ficheros: `Makefile`, `.golangci.yml`,
`cmd/<nombre>/` y `.github/workflows/` en Go; `package.json`, `tsconfig.json`,
`biome.json`, `vite.config.ts`, `index.html`, `src/` y `.github/workflows/` en TypeScript.

## Cómo se trabaja

1. La tarea en el tablero antes de tocar archivos, y ninguna tarea se crea sin que la
   persona la haya confirmado. El ciclo está en [`.tasks-ai/AGENTS.md`](../.tasks-ai/AGENTS.md).
2. Abrir la sesión de memoria con `acm start`; conservar decisiones, aprendizajes y
   hallazgos con `acm aif` cuando surjan y cerrar con `checkpoint` o `close`.
3. Un cambio pequeño se hace y se verifica; un cambio grande va por fases, con la
   documentación al día en cada una.
4. Antes del commit: se lee la tarea entera y se repasa su criterio punto por punto, se
   revisan el diff y la documentación viva (`README.md`, `docs/PRD.md`,
   `docs/architecture.md`, `docs/contracts.md`, `docs/known-risks.md` y `docs/web/`), y se
   ejecuta la puerta:

```bash
./scripts/verify.sh
```

5. Se presenta el informe de preparación del commit, se espera la confirmación explícita
   y se crea el commit con `Refs: {{PREFIX}}-<n>`. Después se cierra la tarea con su motivo.
6. Un cambio de diseño se documenta antes de implementarlo, y su ADR explica qué se
   decidió y por qué.

## Los ADR

Una decisión durable vive en el tablero y se escribe con el producto. `docs/decisions/`
es su exportación generada: editar un archivo exportado a mano no cambia la decisión.

```bash
.tasks-ai/bin/tasks-ai adr create --title "..." --deciders "..."   # ADR-001, en proposed
.tasks-ai/bin/tasks-ai adr edit 1 --status accepted               # congela el cuerpo
.tasks-ai/bin/tasks-ai adr export --dir docs/decisions            # escribe la exportación
.tasks-ai/bin/tasks-ai adr export --dir docs/decisions --check    # sale con 1 si hay deriva
```

## Ejecutar

```bash
./serve.sh                # tablero en segundo plano (start, status, stop)
./serve-web.sh           # documentación web en segundo plano (start, status, stop)
./scripts/verify.sh      # verificación de todas las capas instaladas
```

En la capa Go, `make help` lista los atajos disponibles. En la capa TypeScript, los
scripts de `package.json` (`npm run dev`, `npm test`, `npm run typecheck`, `npm run lint`,
`npm run build`).
