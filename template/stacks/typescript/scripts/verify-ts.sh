#!/usr/bin/env bash
# Puerta de verificación de la capa TypeScript: typecheck, lint, pruebas y build.
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$root"

if [[ ! -d node_modules ]]; then
	echo "verify-ts: falta node_modules; ejecuta npm install antes de verificar." >&2
	exit 1
fi

step() { printf '\n==> %s\n' "$1"; }

step "npm run typecheck"
npm run typecheck
printf '[ok] typecheck\n'

step "npm run lint"
npm run lint
printf '[ok] lint\n'

step "npm test"
npm test
printf '[ok] test\n'

step "npm run build"
npm run build
printf '[ok] build\n'
