#!/usr/bin/env python3
"""Materializa un proyecto nuevo con el kit de metodología AGP.

Uso:
    python3 scripts/bootstrap.py <destino> --name "<nombre>" [--stack go|ts]...
        [--prefix tk] [--module <module>] [--person "<persona>"]
        [--port 8890] [--web-port 8765] [--description "<descripción>"]
        [--tasks-ai-bin <ruta>] [--acm-bin <ruta>] [--acm-init <ruta>]
        [--codegraph-bin <ruta>] [--no-codegraph]
        [--no-install] [--dry-run] [--json]

Construye el proyecto en un directorio temporal junto al destino y solo lo publica
cuando todos los pasos terminan bien. Códigos de salida: 0 éxito, 1 fallo
operativo, 2 uso inválido.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE_DIR = ROOT / "template" / "base"
STACK_DIRS = {
    "go": ROOT / "template" / "stacks" / "go",
    "ts": ROOT / "template" / "stacks" / "typescript",
}
STACK_ORDER = ["go", "ts"]

DEFAULT_PREFIX = "tk"
DEFAULT_PERSON = "Alfredo González P."
DEFAULT_PORT = 8890
DEFAULT_WEB_PORT = 8765
DEFAULT_DESCRIPTION = "Proyecto local-first."

SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9-]*$")
PREFIX_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]{0,31}$")
PLACEHOLDER_RE = re.compile(r"\{\{([A-Z_]+)\}\}")

# Ficheros cuyo nombre real empieza por punto y que no se pueden guardar con ese nombre
# dentro del repositorio del boletín.
FILE_NAME_MAP = {"llmignore": ".llmignore"}


class BootstrapError(Exception):
    """Fallo operativo; el proceso sale con código 1."""


class UsageError(BootstrapError):
    """Uso inválido; el proceso sale con código 2."""


def resolve_tasks_ai_bin(explicit: str | None) -> Path | None:
    """Busca el binario de tasks-ai: explícito, entorno, instalación local y PATH."""
    candidates: list[Path] = []
    if explicit:
        candidates.append(Path(explicit).expanduser())
    else:
        env = os.environ.get("TASKS_AI_BIN")
        if env:
            candidates.append(Path(env).expanduser())
        candidates.append(Path.home() / ".local" / "bin" / "tasks-ai")
        candidates.append(Path.home() / "PROJECTS" / "tasks-ai" / ".tasks-ai" / "bin" / "tasks-ai")
        found = shutil.which("tasks-ai")
        if found:
            candidates.append(Path(found))
    for candidate in candidates:
        if candidate.is_file() and os.access(candidate, os.X_OK):
            return candidate
    return None


def resolve_acm_bin(explicit: str | None) -> Path | None:
    """Busca el binario de acm: explícito, entorno, instalación global y PATH."""
    candidates: list[Path] = []
    if explicit:
        candidates.append(Path(explicit).expanduser())
    else:
        env = os.environ.get("ACM_BIN")
        if env:
            candidates.append(Path(env).expanduser())
        candidates.append(Path.home() / ".local" / "bin" / "acm")
        found = shutil.which("acm")
        if found:
            candidates.append(Path(found))
    for candidate in candidates:
        if candidate.is_file() and os.access(candidate, os.X_OK):
            return candidate
    return None


def resolve_acm_init(explicit: str | None) -> Path | None:
    """Busca el init.sh de ACM: explícito, entorno y repositorio local."""
    if explicit:
        candidate = Path(explicit).expanduser()
        return candidate if candidate.is_file() else None
    env = os.environ.get("ACM_INIT")
    if env:
        candidate = Path(env).expanduser()
        if candidate.is_file():
            return candidate
    candidate = Path.home() / "PROJECTS" / "Agent-Continuity-Memory" / "init.sh"
    return candidate if candidate.is_file() else None


def resolve_codegraph_bin(explicit: str | None) -> Path | None:
    """Busca el binario de codegraph: explícito, entorno, instalación local y PATH."""
    candidates: list[Path] = []
    if explicit:
        candidates.append(Path(explicit).expanduser())
    else:
        env = os.environ.get("CODEGRAPH_BIN")
        if env:
            candidates.append(Path(env).expanduser())
        candidates.append(Path.home() / ".local" / "bin" / "codegraph")
        found = shutil.which("codegraph")
        if found:
            candidates.append(Path(found))
    for candidate in candidates:
        if candidate.is_file() and os.access(candidate, os.X_OK):
            return candidate
    return None


def parse_stacks(values: list[str] | None) -> list[str]:
    """Normaliza las capas pedidas al orden fijo go, ts."""
    stacks: list[str] = []
    for value in values or []:
        for part in value.split(","):
            name = part.strip().lower()
            if not name:
                continue
            if name not in STACK_DIRS:
                raise UsageError(
                    f"stack desconocido {name!r}; valores permitidos: {', '.join(STACK_ORDER)}"
                )
            if name not in stacks:
                stacks.append(name)
    return [name for name in STACK_ORDER if name in stacks]


def substitute(text: str, values: dict[str, str]) -> str:
    """Sustituye los marcadores {{CLAVE}} conocidos; un marcador desconocido es un error."""

    def replace(match: re.Match[str]) -> str:
        key = match.group(1)
        if key not in values:
            raise BootstrapError(f"marcador desconocido {{{{${key}}}}}")
        return values[key]

    return PLACEHOLDER_RE.sub(replace, text)


def target_part(part: str) -> str:
    """Traduce un nombre de plantilla al nombre real del proyecto."""
    return FILE_NAME_MAP.get(part, part)


def copy_tree(src_root: Path, dst_root: Path, values: dict[str, str]) -> list[Path]:
    """Copia un árbol de plantilla sustituyendo marcadores en rutas y contenido."""
    copied: list[Path] = []
    for src in sorted(src_root.rglob("*")):
        if not src.is_file():
            continue
        rel = src.relative_to(src_root)
        parts = [substitute(target_part(part), values) for part in rel.parts]
        dst = dst_root.joinpath(*parts)
        dst.parent.mkdir(parents=True, exist_ok=True)
        data = src.read_bytes()
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError:
            dst.write_bytes(data)
        else:
            dst.write_text(substitute(text, values), encoding="utf-8", newline="")
        shutil.copymode(src, dst)
        copied.append(dst)
    return copied


def planned_template_files(values: dict[str, str], stacks: list[str]) -> list[str]:
    """Lista las rutas relativas que producirían las capas por defecto."""
    roots = [BASE_DIR] + [STACK_DIRS[name] for name in stacks]
    files: list[str] = []
    for src_root in roots:
        for src in sorted(src_root.rglob("*")):
            if not src.is_file():
                continue
            rel = src.relative_to(src_root)
            parts = [substitute(target_part(part), values) for part in rel.parts]
            files.append(Path(*parts).as_posix())
    return sorted(files)


def find_remaining_placeholders(root: Path) -> list[str]:
    """Devuelve los ficheros de texto que aún contienen un marcador sin sustituir."""
    hits: list[str] = []
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        if ".git" in path.parts or "node_modules" in path.parts:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        if "{{" in text:
            hits.append(path.relative_to(root).as_posix())
    return hits


def run_command(
    command: list[str],
    cwd: Path,
    label: str,
    env: dict[str, str] | None = None,
) -> str:
    """Ejecuta un subproceso y devuelve su stdout; un fallo corta con su diagnóstico."""
    completed = subprocess.run(
        command,
        cwd=str(cwd),
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if completed.returncode != 0:
        detail = (completed.stderr or completed.stdout).strip()
        raise BootstrapError(f"{label} falló ({completed.returncode}): {detail}")
    return completed.stdout.strip()


def preflight(
    stacks: list[str],
    tasks_ai_explicit: str | None,
    acm_bin_explicit: str | None,
    acm_init_explicit: str | None,
    codegraph_explicit: str | None,
    no_codegraph: bool,
    no_install: bool,
) -> tuple[Path, Path | None, Path | None, Path | None]:
    """Comprueba herramientas y plantillas antes de escribir nada.

    Devuelve el binario de tasks-ai y el mecanismo de ACM elegido: el binario
    `acm` con su comando `init` (preferente) o el `init.sh` heredado. Un
    argumento explícito manda: `--acm-init` fuerza el script y `--acm-bin` el
    binario.
    """
    errors: list[str] = []
    if not BASE_DIR.is_dir():
        errors.append(f"no existe la plantilla base en {BASE_DIR}")
    for name in stacks:
        if not STACK_DIRS[name].is_dir():
            errors.append(f"no existe la plantilla del stack {name} en {STACK_DIRS[name]}")

    if shutil.which("git") is None:
        errors.append("falta git en PATH")
    if shutil.which("bash") is None:
        errors.append("falta bash en PATH")

    tasks_ai_bin = resolve_tasks_ai_bin(tasks_ai_explicit)
    if tasks_ai_bin is None:
        errors.append(
            "no se encuentra el binario tasks-ai: pasa --tasks-ai-bin, TASKS_AI_BIN, "
            "instálalo en ~/.local/bin o ten el repositorio tasks-ai en ~/PROJECTS/tasks-ai"
        )

    acm_bin: Path | None = None
    acm_init: Path | None = None
    if acm_init_explicit:
        candidate = Path(acm_init_explicit).expanduser()
        if candidate.is_file():
            acm_init = candidate
        else:
            errors.append(f"no existe el init.sh de ACM indicado: {candidate}")
    elif acm_bin_explicit:
        candidate = Path(acm_bin_explicit).expanduser()
        if candidate.is_file() and os.access(candidate, os.X_OK):
            acm_bin = candidate
        else:
            errors.append(f"no existe el binario de ACM indicado: {candidate}")
    else:
        acm_bin = resolve_acm_bin(None)
        if acm_bin is None:
            acm_init = resolve_acm_init(None)

    if acm_bin is None and acm_init is None:
        errors.append(
            "no se encuentra ACM: pasa --acm-bin (o ACM_BIN), instala acm en "
            "~/.local/bin, o pasa --acm-init (o ACM_INIT) con el init.sh de "
            "Agent-Continuity-Memory"
        )
    if acm_bin is None and shutil.which("sqlite3") is None:
        errors.append("falta sqlite3 en PATH (lo necesita el init.sh de ACM)")

    codegraph_bin: Path | None = None
    if not no_codegraph:
        if codegraph_explicit:
            candidate = Path(codegraph_explicit).expanduser()
            if candidate.is_file() and os.access(candidate, os.X_OK):
                codegraph_bin = candidate
            else:
                errors.append(f"no existe el binario de codegraph indicado: {candidate}")
        else:
            codegraph_bin = resolve_codegraph_bin(None)

    if "go" in stacks and shutil.which("go") is None:
        errors.append("falta go en PATH para la capa Go")
    if "ts" in stacks and not no_install and shutil.which("npm") is None:
        errors.append("falta npm en PATH para la capa TypeScript (o usa --no-install)")

    if errors:
        raise BootstrapError("; ".join(errors))

    assert tasks_ai_bin is not None
    return tasks_ai_bin, acm_bin, acm_init, codegraph_bin


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="bootstrap.py",
        description="Materializa un proyecto nuevo con el kit de metodología AGP.",
    )
    parser.add_argument("destination", help="Carpeta del proyecto nuevo (inexistente o vacía)")
    parser.add_argument("--name", required=True, help="Nombre visible del proyecto")
    parser.add_argument(
        "--description",
        default=DEFAULT_DESCRIPTION,
        help=f"Descripción de una frase (por defecto: {DEFAULT_DESCRIPTION!r})",
    )
    parser.add_argument(
        "--stack",
        action="append",
        metavar="go|ts",
        help="Capa de stack a instalar; repetible o separada por comas",
    )
    parser.add_argument("--prefix", default=DEFAULT_PREFIX, help="Prefijo de las referencias del tablero")
    parser.add_argument(
        "--module",
        default=None,
        help="Módulo Go (por defecto: github.com/fred66sp/<slug>)",
    )
    parser.add_argument("--person", default=DEFAULT_PERSON, help="Persona responsable del proyecto")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT, help="Puerto del tablero")
    parser.add_argument("--web-port", type=int, default=DEFAULT_WEB_PORT, help="Puerto de la documentación web")
    parser.add_argument("--tasks-ai-bin", default=None, help="Ruta al binario tasks-ai")
    parser.add_argument("--acm-bin", default=None, help="Ruta al binario acm")
    parser.add_argument("--acm-init", default=None, help="Ruta al init.sh de ACM (alternativa a --acm-bin)")
    parser.add_argument("--codegraph-bin", default=None, help="Ruta al binario codegraph")
    parser.add_argument(
        "--no-codegraph",
        action="store_true",
        help="No inicializar el índice local de codegraph",
    )
    parser.add_argument("--no-install", action="store_true", help="No instalar dependencias npm")
    parser.add_argument("--dry-run", action="store_true", help="Enseña lo que haría sin escribir")
    parser.add_argument("--json", action="store_true", help="Salida JSON")
    return parser


def bootstrap(args: argparse.Namespace) -> dict:
    dest = Path(args.destination).expanduser()
    if not dest.is_absolute():
        dest = Path.cwd() / dest
    dest = dest.resolve()

    slug = dest.name
    if not SLUG_RE.match(slug):
        raise UsageError(
            f"el nombre de la carpeta destino {slug!r} no es un slug válido "
            "(minúsculas, números y guiones, empezando por letra o número)"
        )
    name = args.name.strip()
    if not name:
        raise UsageError("--name no puede estar vacío")
    description = args.description.strip()
    if not description:
        raise UsageError("--description no puede estar vacía")
    if not PREFIX_RE.match(args.prefix):
        raise UsageError(
            f"prefijo inválido {args.prefix!r}: debe cumplir {PREFIX_RE.pattern}"
        )
    if not 1 <= args.port <= 65535:
        raise UsageError(f"puerto fuera de rango: {args.port}")
    if not 1 <= args.web_port <= 65535:
        raise UsageError(f"puerto web fuera de rango: {args.web_port}")
    if args.web_port == args.port:
        raise UsageError("--port y --web-port no pueden ser el mismo puerto")

    if dest.exists():
        if not dest.is_dir():
            raise UsageError(f"el destino {dest} existe y no es un directorio")
        if any(dest.iterdir()):
            raise UsageError(f"el destino {dest} no está vacío; no se sobrescribe")

    stacks = parse_stacks(args.stack)
    module = args.module or f"github.com/fred66sp/{slug}"
    person = args.person.strip()
    if not person:
        raise UsageError("--person no puede estar vacía")

    values = {
        "PROJECT_NAME": name,
        "PROJECT_SLUG": slug,
        "PROJECT_DESCRIPTION": description,
        "MODULE": module,
        "PREFIX": args.prefix,
        "PERSON": person,
        "YEAR": str(dt.date.today().year),
        "PORT": str(args.port),
        "WEB_PORT": str(args.web_port),
    }

    tasks_ai_bin, acm_bin, acm_init, codegraph_bin = preflight(
        stacks,
        args.tasks_ai_bin,
        args.acm_bin,
        args.acm_init,
        args.codegraph_bin,
        args.no_codegraph,
        args.no_install,
    )

    warnings: list[str] = []
    if codegraph_bin is None and not args.no_codegraph:
        warnings.append(
            "codegraph no está disponible: no se inicializa el índice local; "
            "pasa --codegraph-bin, define CODEGRAPH_BIN o instálalo en ~/.local/bin"
        )

    layers = ["base", *stacks]
    planned = planned_template_files(values, stacks)
    result: dict = {
        "dry_run": bool(args.dry_run),
        "destination": str(dest),
        "name": name,
        "slug": slug,
        "description": description,
        "module": module,
        "prefix": args.prefix,
        "person": person,
        "port": args.port,
        "web_port": args.web_port,
        "stacks": layers,
        "tasks_ai_bin": str(tasks_ai_bin),
        "acm_mechanism": "acm-init" if acm_bin else "init.sh",
        "acm_bin": str(acm_bin) if acm_bin else None,
        "acm_init": str(acm_init) if acm_init else None,
        "codegraph_bin": str(codegraph_bin) if codegraph_bin else None,
        "warnings": warnings,
        "files": planned,
    }

    if args.dry_run:
        return result

    dest.parent.mkdir(parents=True, exist_ok=True)
    work = Path(tempfile.mkdtemp(prefix=f".bootstrap-{slug}-", dir=dest.parent))
    stage = work / slug

    try:
        stage.mkdir()
        copy_tree(BASE_DIR, stage, values)
        for stack in stacks:
            copy_tree(STACK_DIRS[stack], stage, values)

        settings_dir = stage / ".tasks-ai"
        settings_dir.mkdir(parents=True, exist_ok=True)
        settings = {
            "prefix": args.prefix,
            "person": person,
            "db": "tasks.db",
            "http": {"host": "127.0.0.1", "port": args.port},
            "log": {"level": "info"},
        }
        (settings_dir / "settings.json").write_text(
            json.dumps(settings, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
            newline="",
        )

        # El .git propio va antes de tasks-ai init: install.Root sube hasta el .git más
        # cercano y, sin este, instalaría el tablero en un repositorio ancestro.
        run_command(["git", "init", "-b", "main"], stage, "git init")
        run_command(
            [str(tasks_ai_bin), "init", "--prefix", args.prefix],
            stage,
            "tasks-ai init",
        )
        run_command(
            [str(tasks_ai_bin), "adr", "export", "--dir", "docs/decisions"],
            stage,
            "tasks-ai adr export",
        )

        acm_env = os.environ.copy()
        acm_env["ACM_HOME"] = str(stage)
        if acm_bin is not None:
            run_command([str(acm_bin), "init"], stage, "acm init", env=acm_env)
        else:
            assert acm_init is not None
            run_command(["bash", str(acm_init)], stage, "ACM init.sh", env=acm_env)

        if "go" in stacks:
            run_command(["go", "mod", "init", module], stage, "go mod init")
        if "ts" in stacks and not args.no_install:
            run_command(
                ["npm", "install", "--no-audit", "--no-fund"],
                stage,
                "npm install",
            )

        if codegraph_bin is not None:
            run_command(
                [str(codegraph_bin), "init", "--yes", "."],
                stage,
                "codegraph init",
            )

        leftovers = find_remaining_placeholders(stage)
        if leftovers:
            raise BootstrapError(
                "quedan marcadores sin sustituir en: " + ", ".join(leftovers)
            )

        if dest.exists():
            dest.rmdir()
        os.rename(stage, dest)
        shutil.rmtree(work, ignore_errors=True)
    except Exception:
        shutil.rmtree(work, ignore_errors=True)
        raise

    result["files"] = sorted(
        path.relative_to(dest).as_posix()
        for path in dest.rglob("*")
        if path.is_file() and ".git" not in path.parts and "node_modules" not in path.parts
    )
    return result


def render_text(result: dict) -> str:
    """Presenta el resultado de una simulación o de una creación."""
    lines: list[str] = []
    if result["dry_run"]:
        lines.append("Simulación (--dry-run): no se escribe nada.")
    else:
        lines.append(f"Proyecto creado en {result['destination']}")
    lines.append(f"Proyecto: {result['name']} ({result['slug']})")
    lines.append(f"Descripción: {result['description']}")
    lines.append(f"Capas: {', '.join(result['stacks'])}")
    lines.append(
        f"Tablero: prefijo {result['prefix']}, puerto {result['port']}, "
        f"persona {result['person']}"
    )
    lines.append(f"Documentación web: puerto {result['web_port']}")
    lines.append(f"Módulo Go: {result['module']}")
    lines.append(f"tasks-ai: {result['tasks_ai_bin']}")
    if result["acm_mechanism"] == "acm-init":
        lines.append(f"ACM: acm init ({result['acm_bin']})")
    else:
        lines.append(f"ACM: init.sh ({result['acm_init']})")
    if result["codegraph_bin"]:
        lines.append(f"codegraph: {result['codegraph_bin']} (init automático)")
    else:
        lines.append("codegraph: no se inicializa")
    lines.append(f"Ficheros de plantilla: {len(result['files'])}")
    if result["dry_run"]:
        for rel in result["files"]:
            lines.append(f"  {rel}")
    else:
        lines.append("")
        lines.append("Siguientes pasos:")
        lines.append(f"  cd {result['destination']}")
        lines.append("  acm start")
        lines.append("  ./scripts/verify.sh")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        result = bootstrap(args)
    except UsageError as exc:
        print(f"bootstrap: {exc}", file=sys.stderr)
        return 2
    except BootstrapError as exc:
        print(f"bootstrap: {exc}", file=sys.stderr)
        return 1

    for warning in result.get("warnings", []):
        print(f"bootstrap: aviso: {warning}", file=sys.stderr)

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(render_text(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
