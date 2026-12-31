# Atajos del proyecto.

GO := go

.PHONY: help verify test test-race coverage lint lint-fix fmt clean

help: ## Muestra los objetivos disponibles
	@echo "Uso: make [objetivo]"
	@grep -E '^[a-z-]+:.*##' $(MAKEFILE_LIST) | sed 's/:.*##/ → /'

verify: ## Ejecuta la puerta única de verificación del proyecto
	./scripts/verify.sh

test: ## Ejecuta las pruebas del proyecto
	$(GO) test ./...

test-race: ## Ejecuta las pruebas buscando carreras
	$(GO) test -race ./...

coverage: ## Mide la cobertura de las pruebas y deja el perfil en coverage/
	@mkdir -p coverage
	$(GO) test ./... -coverprofile=coverage/profile.out
	$(GO) tool cover -func=coverage/profile.out

lint: ## Revisa el código con el linter
	golangci-lint run ./...

lint-fix: ## Revisa el código corrigiendo lo que el linter sepa corregir
	golangci-lint run --fix ./...

fmt: ## Formatea el código
	golangci-lint fmt ./...

clean: ## Retira lo que generan las pruebas
	rm -rf coverage/
