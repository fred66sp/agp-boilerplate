# Registro de cambios

Cambios con valor para quien usa el proyecto, por versión. El formato sigue las
recomendaciones de *Keep a Changelog* y el versionado es semántico. Lo que se anota aquí
al publicar; la historia de cada cambio, commit a commit, vive en Git.

## [Sin publicar]

### Añadido

- Inicialización automática del índice local de codegraph (`codegraph init --yes .`) al
  materializar un proyecto, con `--no-codegraph` para omitirlo y aviso sin corte si el
  binario no está disponible.
- Plantilla base con el kit de metodología AGP: documentación raíz, mapa para agentes,
  política Git, tablero, memoria ACM, scripts de servidores y puerta de verificación.
- Capas opcionales de Go (módulo, Makefile, `.golangci.yml`, workflows y puerta de
  verificación) y TypeScript (Vite, TypeScript, Vitest, Biome, workflow y puerta de
  verificación).
- Materializador `scripts/bootstrap.py` con marcadores, preflight de herramientas,
  construcción temporal, publicación atómica, `--dry-run` y salida JSON.
- Batería de pruebas `tests/bootstrap_test.py` y puerta `scripts/verify.sh`.
