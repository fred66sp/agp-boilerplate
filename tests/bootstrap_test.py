#!/usr/bin/env python3
"""Batería del materializador: ejecuta el boletín en directorios temporales y comprueba el resultado."""

from __future__ import annotations

import json
import os
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BOOTSTRAP = ROOT / "scripts" / "bootstrap.py"

sys.path.insert(0, str(ROOT / "scripts"))
import bootstrap  # noqa: E402

TASKS_AI_BIN = bootstrap.resolve_tasks_ai_bin(None)
ACM_BIN = bootstrap.resolve_acm_bin(None)
ACM_INIT = bootstrap.resolve_acm_init(None)
CODEGRAPH_BIN = bootstrap.resolve_codegraph_bin(None)
TOOLS_AVAILABLE = TASKS_AI_BIN is not None and (ACM_BIN is not None or ACM_INIT is not None)
TOOLS_REASON = "tasks-ai o ACM no están disponibles en esta máquina"
CODEGRAPH_AVAILABLE = CODEGRAPH_BIN is not None
CODEGRAPH_REASON = "codegraph no está disponible en esta máquina"
NPM_AVAILABLE = shutil.which("npm") is not None
NPM_REASON = "npm no está disponible en esta máquina"
TMP_BASE = Path("/tmp/opencode") if Path("/tmp/opencode").is_dir() else None


def run_bootstrap(
    *args: str, cwd: Path | None = None, env: dict[str, str] | None = None
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(BOOTSTRAP), *args],
        cwd=str(cwd) if cwd else None,
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )


def run_script(project: Path, script: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["bash", script],
        cwd=str(project),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )


class BootstrapTest(unittest.TestCase):
    maxDiff = None

    def setUp(self) -> None:
        self.work = Path(tempfile.mkdtemp(prefix="bootstrap-test-", dir=TMP_BASE))

    def tearDown(self) -> None:
        shutil.rmtree(self.work, ignore_errors=True)

    # --- validación de argumentos -------------------------------------------------

    def test_help_shows_usage(self) -> None:
        result = run_bootstrap("--help")
        self.assertEqual(result.returncode, 0)
        self.assertIn("destination", result.stdout)
        self.assertIn("--stack", result.stdout)

    def test_rejects_non_empty_destination(self) -> None:
        dest = self.work / "occupied"
        dest.mkdir()
        marker = dest / "keep.txt"
        marker.write_text("no tocar", encoding="utf-8")

        result = run_bootstrap(str(dest), "--name", "Occupied")

        self.assertEqual(result.returncode, 2)
        self.assertIn("no está vacío", result.stderr)
        self.assertEqual(marker.read_text(encoding="utf-8"), "no tocar")
        self.assertFalse((dest / ".tasks-ai").exists())

    def test_rejects_invalid_slug(self) -> None:
        dest = self.work / "Bad_Name"
        result = run_bootstrap(str(dest), "--name", "Malo")
        self.assertEqual(result.returncode, 2)
        self.assertIn("slug", result.stderr)
        self.assertFalse(dest.exists())

    def test_rejects_invalid_prefix(self) -> None:
        dest = self.work / "bad-prefix"
        result = run_bootstrap(str(dest), "--name", "Malo", "--prefix", "mal prefijo")
        self.assertEqual(result.returncode, 2)
        self.assertIn("prefijo", result.stderr)
        self.assertFalse(dest.exists())

    def test_rejects_invalid_port(self) -> None:
        dest = self.work / "bad-port"
        result = run_bootstrap(str(dest), "--name", "Malo", "--port", "70000")
        self.assertEqual(result.returncode, 2)
        self.assertIn("puerto", result.stderr)
        self.assertFalse(dest.exists())

    def test_rejects_same_board_and_web_port(self) -> None:
        dest = self.work / "same-port"
        result = run_bootstrap(str(dest), "--name", "Malo", "--port", "9000", "--web-port", "9000")
        self.assertEqual(result.returncode, 2)
        self.assertIn("mismo puerto", result.stderr)
        self.assertFalse(dest.exists())

    @unittest.skipUnless(TOOLS_AVAILABLE, TOOLS_REASON)
    def test_dry_run_writes_nothing(self) -> None:
        dest = self.work / "planned"
        result = run_bootstrap(
            str(dest),
            "--name",
            "Planned",
            "--stack",
            "go",
            "--stack",
            "ts",
            "--web-port",
            "8799",
            "--dry-run",
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Simulación", result.stdout)
        self.assertIn("cmd/planned/main.go", result.stdout)
        self.assertIn("Documentación web: puerto 8799", result.stdout)
        self.assertFalse(dest.exists())
        self.assertEqual(list(self.work.glob(".bootstrap-*")), [])

    @unittest.skipUnless(TOOLS_AVAILABLE, TOOLS_REASON)
    def test_dry_run_json(self) -> None:
        dest = self.work / "planned-json"
        result = run_bootstrap(str(dest), "--name", "Planned", "--dry-run", "--json")

        self.assertEqual(result.returncode, 0, result.stderr)
        data = json.loads(result.stdout)
        self.assertTrue(data["dry_run"])
        self.assertEqual(data["slug"], "planned-json")
        self.assertEqual(data["stacks"], ["base"])
        self.assertIn("AGENTS.md", data["files"])

    def test_missing_tasks_ai_binary_fails_without_trace(self) -> None:
        dest = self.work / "no-tools"
        result = run_bootstrap(
            str(dest), "--name", "Sin herramientas", "--tasks-ai-bin", str(self.work / "no-existe")
        )

        self.assertEqual(result.returncode, 1)
        self.assertIn("tasks-ai", result.stderr)
        self.assertFalse(dest.exists())
        self.assertEqual(list(self.work.glob(".bootstrap-*")), [])

    def test_missing_acm_init_fails_without_trace(self) -> None:
        dest = self.work / "no-acm"
        result = run_bootstrap(
            str(dest), "--name", "Sin ACM", "--acm-init", str(self.work / "no-existe.sh")
        )

        self.assertEqual(result.returncode, 1)
        self.assertIn("ACM", result.stderr)
        self.assertFalse(dest.exists())
        self.assertEqual(list(self.work.glob(".bootstrap-*")), [])

    # --- creación real ------------------------------------------------------------

    @unittest.skipUnless(TOOLS_AVAILABLE, TOOLS_REASON)
    def test_base_only(self) -> None:
        dest = self.work / "base-only"
        result = run_bootstrap(
            str(dest),
            "--name",
            "Base Solo",
            "--description",
            "Una prueba base.",
            "--prefix",
            "bs",
            "--port",
            "8895",
            "--web-port",
            "8795",
            "--no-install",
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assert_common(dest, prefix="bs", port=8895, web_port=8795, person=bootstrap.DEFAULT_PERSON)
        self.assertTrue((dest / "docs" / "web" / "index.html").is_file())
        self.assertFalse((dest / "go.mod").exists())
        self.assertFalse((dest / "package.json").exists())
        self.assertFalse((dest / "Makefile").exists())
        self.assertIn("Una prueba base.", (dest / "README.md").read_text(encoding="utf-8"))

    @unittest.skipUnless(TOOLS_AVAILABLE, TOOLS_REASON)
    def test_go_stack(self) -> None:
        dest = self.work / "go-app"
        result = run_bootstrap(str(dest), "--name", "Go App", "--stack", "go", "--no-install")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assert_common(dest, prefix="tk", port=8890, web_port=8765, person=bootstrap.DEFAULT_PERSON)
        self.assertIn("module github.com/fred66sp/go-app", (dest / "go.mod").read_text(encoding="utf-8"))
        self.assertTrue((dest / "cmd" / "go-app" / "main.go").is_file())
        self.assertTrue((dest / "cmd" / "go-app" / "main_test.go").is_file())
        self.assertTrue((dest / "Makefile").is_file())
        self.assertTrue((dest / ".golangci.yml").is_file())
        for workflow in ("tests.yml", "lint.yml", "security.yml"):
            self.assertTrue((dest / ".github" / "workflows" / workflow).is_file())
        self.assertFalse((dest / "package.json").exists())

        verify = run_script(dest, "scripts/verify-go.sh")
        self.assertEqual(verify.returncode, 0, verify.stdout + verify.stderr)
        self.assertIn("[ok] go test", verify.stdout)

    @unittest.skipUnless(TOOLS_AVAILABLE and NPM_AVAILABLE, TOOLS_REASON + " o " + NPM_REASON)
    def test_typescript_stack(self) -> None:
        dest = self.work / "ts-app"
        result = run_bootstrap(str(dest), "--name", "TS App", "--stack", "ts")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assert_common(dest, prefix="tk", port=8890, web_port=8765, person=bootstrap.DEFAULT_PERSON)
        self.assertTrue((dest / "package-lock.json").is_file())
        self.assertTrue((dest / "src" / "greet.test.ts").is_file())
        self.assertFalse((dest / "go.mod").exists())
        self.assertFalse((dest / "Makefile").exists())
        package = json.loads((dest / "package.json").read_text(encoding="utf-8"))
        self.assertEqual(package["name"], "ts-app")
        self.assertIn("typecheck", package["scripts"])

        verify = run_script(dest, "scripts/verify-ts.sh")
        self.assertEqual(verify.returncode, 0, verify.stdout + verify.stderr)
        self.assertIn("[ok] build", verify.stdout)

    @unittest.skipUnless(TOOLS_AVAILABLE, TOOLS_REASON)
    def test_typescript_stack_without_install_fails_with_clear_message(self) -> None:
        dest = self.work / "ts-no-modules"
        result = run_bootstrap(str(dest), "--name", "TS Sin Módulos", "--stack", "ts", "--no-install")

        self.assertEqual(result.returncode, 0, result.stderr)
        verify = run_script(dest, "scripts/verify-ts.sh")
        self.assertEqual(verify.returncode, 1)
        self.assertIn("npm install", verify.stderr)

    @unittest.skipUnless(TOOLS_AVAILABLE and NPM_AVAILABLE, TOOLS_REASON + " o " + NPM_REASON)
    def test_go_and_typescript_stack(self) -> None:
        dest = self.work / "full-app"
        result = run_bootstrap(
            str(dest),
            "--name",
            "Full App",
            "--description",
            "Aplicación completa.",
            "--stack",
            "go",
            "--stack",
            "ts",
            "--prefix",
            "fa",
            "--port",
            "8896",
            "--web-port",
            "8796",
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assert_common(dest, prefix="fa", port=8896, web_port=8796, person=bootstrap.DEFAULT_PERSON)
        self.assertTrue((dest / "go.mod").is_file())
        self.assertTrue((dest / "package.json").is_file())
        self.assertTrue((dest / "package-lock.json").is_file())
        self.assertIn("fa-N", (dest / ".pi" / "agents" / "tasks-ai-worker.md").read_text(encoding="utf-8"))

        verify = run_script(dest, "scripts/verify.sh")
        self.assertEqual(verify.returncode, 0, verify.stdout + verify.stderr)
        self.assertIn("[ok] go test", verify.stdout)
        self.assertIn("[ok] typecheck", verify.stdout)


    @unittest.skipUnless(TOOLS_AVAILABLE and CODEGRAPH_AVAILABLE, TOOLS_REASON + " o " + CODEGRAPH_REASON)
    def test_initializes_codegraph(self) -> None:
        dest = self.work / "codegraph-app"
        result = run_bootstrap(str(dest), "--name", "CodeGraph App", "--no-install")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("codegraph:", result.stdout)
        self.assertTrue((dest / ".codegraph" / "codegraph.db").is_file())
        status = subprocess.run(
            [str(CODEGRAPH_BIN), "status", str(dest)],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        self.assertEqual(status.returncode, 0, status.stdout + status.stderr)
        untracked = subprocess.run(
            ["git", "status", "--porcelain", "--untracked-files=all"],
            cwd=str(dest),
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        self.assertNotIn(".codegraph", untracked.stdout)

    @unittest.skipUnless(TOOLS_AVAILABLE, TOOLS_REASON)
    def test_no_codegraph_flag_skips_index(self) -> None:
        dest = self.work / "no-codegraph"
        result = run_bootstrap(str(dest), "--name", "Sin CodeGraph", "--no-codegraph", "--no-install")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse((dest / ".codegraph").exists())
        self.assertIn("codegraph: no se inicializa", result.stdout)

    @unittest.skipUnless(TOOLS_AVAILABLE, TOOLS_REASON)
    def test_missing_codegraph_binary_fails_without_trace(self) -> None:
        dest = self.work / "bad-codegraph"
        result = run_bootstrap(
            str(dest),
            "--name",
            "CodeGraph Malo",
            "--codegraph-bin",
            str(self.work / "no-existe-codegraph"),
        )

        self.assertEqual(result.returncode, 1)
        self.assertIn("codegraph", result.stderr)
        self.assertFalse(dest.exists())
        self.assertEqual(list(self.work.glob(".bootstrap-*")), [])

    @unittest.skipUnless(TOOLS_AVAILABLE, TOOLS_REASON)
    def test_missing_codegraph_auto_warns_and_continues(self) -> None:
        dest = self.work / "no-codegraph-path"
        fake_home = self.work / "home"
        fake_home.mkdir()
        env = os.environ.copy()
        env["HOME"] = str(fake_home)
        env["PATH"] = "/usr/bin:/bin"
        env["TASKS_AI_BIN"] = str(TASKS_AI_BIN)
        if ACM_BIN is not None:
            env["ACM_BIN"] = str(ACM_BIN)
        elif ACM_INIT is not None:
            env["ACM_INIT"] = str(ACM_INIT)
        result = run_bootstrap(
            str(dest), "--name", "Sin CodeGraph en PATH", "--no-install", env=env
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("codegraph no está disponible", result.stderr)
        self.assertIn("codegraph: no se inicializa", result.stdout)
        self.assertTrue(dest.is_dir())
        self.assertFalse((dest / ".codegraph").exists())

    @unittest.skipUnless(TASKS_AI_BIN and ACM_BIN, "el binario acm no está disponible")
    def test_prefers_acm_init_when_available(self) -> None:
        dest = self.work / "acm-preferred"
        result = run_bootstrap(str(dest), "--name", "ACM Preferido", "--no-install")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("ACM: acm init", result.stdout)

    @unittest.skipUnless(TASKS_AI_BIN and ACM_INIT, "el init.sh de ACM no está disponible")
    def test_acm_init_fallback_uses_init_sh(self) -> None:
        dest = self.work / "acm-fallback"
        result = run_bootstrap(
            str(dest),
            "--name",
            "ACM Fallback",
            "--acm-init",
            str(ACM_INIT),
            "--no-install",
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("ACM: init.sh", result.stdout)
        connection = sqlite3.connect(dest / ".agent-memory" / "memory.db")
        try:
            tables = connection.execute(
                "SELECT count(*) FROM sqlite_master WHERE type='table' AND name IN "
                "('meta','sessions','observations','checkpoints','preferences')"
            ).fetchone()[0]
        finally:
            connection.close()
        self.assertEqual(tables, 5)

    # --- comprobaciones comunes -----------------------------------------------------

    def assert_common(
        self, dest: Path, *, prefix: str, port: int, web_port: int, person: str
    ) -> None:
        self.assertTrue(dest.is_dir())
        self.assertEqual(list(self.work.glob(".bootstrap-*")), [])
        self.assert_no_placeholders(dest)

        for rel in (
            "AGENTS.md",
            "CONTRIBUTING.md",
            "README.md",
            "CHANGELOG.md",
            "LICENSE",
            ".gitattributes",
            ".gitignore",
            ".llmignore",
            ".doc-inventory-ignore",
            "llms.txt",
            "opencode.jsonc",
            "serve.sh",
            "serve-web.sh",
            "scripts/verify.sh",
            ".pi/settings.json",
            ".pi/agents/tasks-ai-worker.md",
            ".opencode/commands/session-acm-start.md",
            "docs/PRD.md",
            "docs/architecture.md",
            "docs/contracts.md",
            "docs/development.md",
            "docs/known-risks.md",
            "docs/decisions/README.md",
        ):
            self.assertTrue((dest / rel).is_file(), f"falta {rel}")

        branch = subprocess.run(
            ["git", "branch", "--show-current"],
            cwd=str(dest),
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        self.assertEqual(branch.stdout.strip(), "main")

        head = subprocess.run(
            ["git", "rev-parse", "--verify", "HEAD"],
            cwd=str(dest),
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        self.assertNotEqual(head.returncode, 0, "el bootstrap no debe crear commits")

        settings = json.loads((dest / ".tasks-ai" / "settings.json").read_text(encoding="utf-8"))
        self.assertEqual(settings["prefix"], prefix)
        self.assertEqual(settings["person"], person)
        self.assertEqual(settings["http"]["port"], port)
        self.assertEqual((dest / ".tasks-ai" / "VERSION").read_text(encoding="utf-8").strip(), "0.2.0")

        serve_sh = (dest / "serve.sh").read_text(encoding="utf-8")
        self.assertIn(f"port:-{port}", serve_sh)
        serve_web_sh = (dest / "serve-web.sh").read_text(encoding="utf-8")
        self.assertIn(f"PORT:-{web_port}", serve_web_sh)
        agents = (dest / "AGENTS.md").read_text(encoding="utf-8")
        self.assertIn(f"http://127.0.0.1:{web_port}", agents)
        readme = (dest / "README.md").read_text(encoding="utf-8")
        self.assertIn(f"http://127.0.0.1:{web_port}", readme)

        if CODEGRAPH_AVAILABLE:
            self.assertTrue((dest / ".codegraph" / "codegraph.db").is_file())

        connection = sqlite3.connect(dest / ".agent-memory" / "memory.db")
        try:
            tables = connection.execute(
                "SELECT count(*) FROM sqlite_master WHERE type='table' AND name IN "
                "('meta','sessions','observations','checkpoints','preferences')"
            ).fetchone()[0]
            self.assertEqual(tables, 5)
            project_name = connection.execute(
                "SELECT value FROM meta WHERE name='project_name'"
            ).fetchone()[0]
            self.assertEqual(project_name, dest.name)
        finally:
            connection.close()

        aif = subprocess.run(
            [str(dest / ".tasks-ai" / "bin" / "tasks-ai"), "aif"],
            cwd=str(dest),
            input='{"aif":"0.2"}',
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        self.assertEqual(aif.returncode, 0, aif.stderr)
        discovery = json.loads(aif.stdout)
        self.assertIn("operations", discovery)
        self.assertIn(
            "tasks_board", [operation["id"] for operation in discovery["operations"]]
        )

        decisions = (dest / "docs" / "decisions" / "README.md").read_text(encoding="utf-8")
        self.assertIn("Generated by tasks-ai adr export", decisions)

    def assert_no_placeholders(self, root: Path) -> None:
        hits = []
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
        self.assertEqual(hits, [], f"quedan marcadores sin sustituir: {hits}")


if __name__ == "__main__":
    unittest.main()
