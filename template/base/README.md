# {{PROJECT_NAME}}

{{PROJECT_DESCRIPTION}}

> Este README está en español porque el resto del proyecto lo está. Salvo los mensajes de
> commit, que van en inglés.

## Empezar

### Requisitos

- Bash y Python 3 para los scripts del repositorio (`serve.sh`, `serve-web.sh`,
  `scripts/verify.sh`).
- Los requisitos de cada stack instalado: Go 1.27 para la capa Go; Node y npm para la capa
  TypeScript.
- `tasks-ai` y `acm` en el `PATH` o en `.tasks-ai/bin/tasks-ai` y `~/.local/bin/acm` para
  el tablero y la memoria de sesión.

### Arrancar

```bash
./serve.sh                # tablero en http://127.0.0.1:{{PORT}} (start, status, stop)
./serve-web.sh           # documentación web en http://127.0.0.1:{{WEB_PORT}} (start, status, stop)
./scripts/verify.sh      # puerta única de verificación del proyecto
```

Los atajos de cada stack están en sus ficheros de configuración: `Makefile` en la capa Go
y los scripts de `package.json` en la capa TypeScript.

## Documentación

Cada documento responde a una pregunta:

| Documento | Qué escribe | Qué no |
|---|---|---|
| `README.md` | Qué es el producto y cómo arrancarlo | Estado, historia, decisiones |
| `CONTRIBUTING.md` | Ramas, commits, verificación e integración | Requisitos, arquitectura |
| `AGENTS.md` | Mapa de navegación a las fuentes canónicas | Reglas, estado, planes |
| `CHANGELOG.md` | Lo que cambió en cada versión publicada | Planes, estado |
| `docs/PRD.md` | Requisitos, alcance y criterios de aceptación | Diseño técnico, estado |
| `docs/architecture.md` | Cómo está construido y por qué | Requisitos, procedimientos |
| `docs/contracts.md` | Formas de datos y acuerdos que no se pueden romper | Narrativa de producto |
| `docs/development.md` | Estructura, ejecución y cómo se trabaja | Estado, historia |
| `docs/known-risks.md` | Riesgos vivos, resueltos y deuda aceptada | Requisitos, planes |
| `docs/decisions/` | La exportación generada de las decisiones durables (ADR) | El registro de lo trivial |
| `docs/web/index.html` | La guía de uso del producto | Requisitos, decisiones |
| `.tasks-ai/` | El trabajo: tareas, criterios y evidencia | Documentación |

## Licencia

Distribuido bajo la licencia [MIT](LICENSE).
