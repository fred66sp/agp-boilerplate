#!/usr/bin/env bash
# Puerta única de verificación: ejecuta las comprobaciones de cada capa instalada.
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$root"

ran=0
for gate in scripts/verify-go.sh scripts/verify-ts.sh; do
	if [[ -f "$gate" ]]; then
		bash "$gate"
		ran=1
	fi
done

if [[ "$ran" -eq 0 ]]; then
	echo "verify: no hay capas de stack instaladas; nada que comprobar." >&2
fi
