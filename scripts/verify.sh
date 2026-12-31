#!/usr/bin/env bash
# Puerta de verificación del boletín: sintaxis, plantillas no ignoradas y batería completa.
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$root"

python3 -m py_compile scripts/bootstrap.py tests/bootstrap_test.py

ignored="$(git status --porcelain --ignored template 2>/dev/null | grep '^!!' || true)"
if [[ -n "$ignored" ]]; then
	printf '[fallo] Hay ficheros de template/ ignorados por Git:\n%s\n' "$ignored" >&2
	exit 1
fi

python3 tests/bootstrap_test.py "$@"
