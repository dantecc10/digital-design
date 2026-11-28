# ============================================================================
# web/Makefile - Simulador visual (React + Vite + backend Python)
# ============================================================================

NPM ?= npm
BACKEND := python3 backend/server.py

.PHONY: ayuda dev build serve test clean
ayuda:
	@echo "  make dev     backend :8000 + Vite :5173 (recarga automatica)"
	@echo "  make build   compila el frontend en dist/"
	@echo "  make serve   compila y sirve todo en http://localhost:8000"
	@echo "  make test    comprueba la API (health, practicas y simulacion)"
	@echo "  make clean   borra dist/ y node_modules/"

dev:
	@$(NPM) install --no-audit --no-fund
	@bash run-dev.sh

build:
	@$(NPM) install --no-audit --no-fund
	@$(NPM) run build

serve: build
	@$(BACKEND)

test:
	@python3 backend/test_api.py

clean:
	rm -rf dist node_modules
