#!/usr/bin/env bash
# Arranca el backend Python y el servidor de desarrollo de Vite a la vez.
set -uo pipefail

cd "$(dirname "$0")"

python3 backend/server.py --port 8000 &
BACKEND_PID=$!

limpiar() {
    kill "$BACKEND_PID" 2>/dev/null || true
    wait "$BACKEND_PID" 2>/dev/null || true
}
trap limpiar EXIT INT TERM

echo "Backend en http://localhost:8000  |  Frontend en http://localhost:5173"
npm run dev
