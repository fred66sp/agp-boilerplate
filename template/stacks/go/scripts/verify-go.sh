#!/usr/bin/env bash
# Puerta de verificación de la capa Go: formato, compilación, pruebas, vet y linter.
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$root"

step() { printf '\n==> %s\n' "$1"; }

step "gofmt -l ."
unformatted="$(gofmt -l .)"
if [[ -n "$unformatted" ]]; then
	printf '[fallo] Ficheros sin formatear:\n%s\n' "$unformatted" >&2
	exit 1
fi
printf '[ok] gofmt\n'

step "go build ./..."
go build ./...
printf '[ok] go build\n'

step "go test ./..."
go test ./...
printf '[ok] go test\n'

step "go vet ./..."
go vet ./...
printf '[ok] go vet\n'

step "golangci-lint run ./..."
if command -v golangci-lint >/dev/null 2>&1; then
	golangci-lint run ./...
	printf '[ok] golangci-lint\n'
else
	printf '[omitido] golangci-lint no está instalado: la puerta no cubre el lint.\n'
fi
