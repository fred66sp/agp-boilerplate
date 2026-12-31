# Desarrollo

Cómo está organizado el boletín, cómo se prueba y cómo se mantiene.

## Estructura

| Ruta | Qué es |
|---|---|
| `scripts/bootstrap.py` | Materializador de proyectos nuevos |
| `tests/bootstrap_test.py` | Batería de pruebas del materializador |
| `scripts/verify.sh` | Puerta de verificación del boletín |
| `template/base/` | Plantilla común a todo proyecto nuevo |
| `template/stacks/go/` | Capa Go opcional |
| `template/stacks/typescript/` | Capa TypeScript opcional |
| `docs/` | Documentación del boletín (PRD, arquitectura, este desarrollo, ADR) |
| `.tasks-ai/` | Tablero del proyecto: instrucciones, contrato de etiquetas, ajustes y versión |
| `.agent-memory/` | Memoria ACM del boletín (estado local, no viaja) |
| `serve.sh`, `serve-web.sh` | Servidores en segundo plano del tablero y de la documentación |

## Cómo se trabaja

1. La tarea en el tablero antes de tocar archivos. El ciclo está en
   [`.tasks-ai/AGENTS.md`](../.tasks-ai/AGENTS.md).
2. Abrir la sesión de memoria con `acm start`; conservar decisiones, aprendizajes y
   hallazgos con `acm aif` cuando surjan y cerrar con `checkpoint` o `close`.
3. Al cambiar una plantilla, mantener los marcadores `{{CLAVE}}` documentados en
   [`architecture.md`](architecture.md) y no dejar valores de un producto concreto.
4. Al añadir un fichero bajo `template/`, comprobar que Git no lo ignora por culpa del
   `.gitignore` de la propia plantilla (`scripts/verify.sh` lo comprueba).

## Pruebas y puerta

```bash
./scripts/verify.sh
```

Ejecuta:

1. `python3 -m py_compile scripts/bootstrap.py tests/bootstrap_test.py`.
2. Que `git status --porcelain --ignored template` no tenga entradas `!!`.
3. `python3 tests/bootstrap_test.py`, que cubre:
   - ayuda y validaciones de argumentos (slug, prefijo, puertos, destino no vacío);
   - `--dry-run` (texto y JSON) sin escritura ni temporales;
   - fallos limpios cuando falta `tasks-ai` o ACM;
   - memoria ACM con `acm init` por defecto y con `--acm-init` como alternativa;
   - puertos del tablero (`--port`) y de la documentación (`--web-port`) sustituidos;
   - codegraph: índice creado si está disponible, omisión con `--no-codegraph`, error sin
     restos con `--codegraph-bin` inexistente y aviso sin corte si no está disponible;
   - base sola: ficheros comunes, `.tasks-ai` 0.2.0, descubrimiento AIF, esquema ACM con
     `project_name` = slug, `docs/decisions/README.md` generado, Git en `main` sin commits y
     sin marcadores residuales;
   - capa Go: `go.mod`, árbol `cmd/<slug>/`, `Makefile`, `.golangci.yml`, workflows y
     `scripts/verify-go.sh` en verde;
   - capa TypeScript: `package.json`, `package-lock.json`, prueba y `scripts/verify-ts.sh`
     en verde tras `npm install`, y error claro si faltan `node_modules`;
   - base + Go + TypeScript: ambas puertas a través de `scripts/verify.sh`.

La batería completa necesita `tasks-ai`, `acm` (o el `init.sh` de ACM), `go` y `npm`;
`codegraph` es opcional: si está disponible se prueba su inicialización y si falta se
prueba el aviso sin corte. Si falta alguna otra herramienta, los casos que la necesitan se
omiten y se declara el motivo.

## Mantener las plantillas

- **Añadir un fichero común**: créalo en `template/base/` con los marcadores
  correspondientes y añade su ruta a las comprobaciones de `tests/bootstrap_test.py` si es
  parte del contrato.
- **Actualizar el tablero de un proyecto generado**: se hace en el proyecto con
  `.tasks-ai/bin/tasks-ai upgrade`; el boletín no guarda copias del contrato del tablero.
- **Actualizar dependencias de la capa TypeScript**: cambia las versiones exactas en
  `template/stacks/typescript/package.json` (Biome, TypeScript, Vite y Vitest) y pasa la
  batería; la prueba ejecuta `npm install`, `typecheck`, `lint` (Biome), `test` y `build`
  reales.
- **Actualizar la capa Go**: cambia `.golangci.yml`, `Makefile` o los workflows y pasa la
  batería; la prueba ejecuta `scripts/verify-go.sh` real.

## Los ADR

```bash
.tasks-ai/bin/tasks-ai adr create --title "..." --deciders "..."
.tasks-ai/bin/tasks-ai adr edit 1 --status accepted
.tasks-ai/bin/tasks-ai adr export --dir docs/decisions
.tasks-ai/bin/tasks-ai adr export --dir docs/decisions --check
```

`docs/decisions/README.md` es la exportación generada: no se edita a mano.
