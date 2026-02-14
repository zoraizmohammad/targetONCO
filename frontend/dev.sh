#!/usr/bin/env bash
# ── targetONCO dev server ──────────────────────────────
# Starts both the FastAPI backend and Vite frontend in one terminal.
# Usage: ./frontend/dev.sh
#
# Tip: activate your conda/venv first if biomni is installed there:
#   conda activate treehacks26 && ./frontend/dev.sh

ROOT="$(cd "$(dirname "$0")/.." && pwd)"

# ── Resolve python/pip (prefer 3.11+, then venv, then system) ──
if command -v python3.11 &>/dev/null; then
  PY=python3.11
elif command -v python &>/dev/null; then
  PY=python
elif command -v python3 &>/dev/null; then
  PY=python3
else
  echo "ERROR: python not found. Install Python >= 3.11 or activate your conda env."
  exit 1
fi
PIP="$PY -m pip"

echo "Using: $($PY --version) at $(which $PY)"

cleanup() {
  echo ""
  echo "Shutting down..."
  [ -n "$BACKEND_PID" ] && kill $BACKEND_PID 2>/dev/null
  [ -n "$FRONTEND_PID" ] && kill $FRONTEND_PID 2>/dev/null
  wait 2>/dev/null
  echo "Done."
}
trap cleanup EXIT INT TERM

# ── Install frontend deps if needed ────────────────────
if [ ! -d "$ROOT/frontend/node_modules" ]; then
  echo "Installing frontend dependencies..."
  (cd "$ROOT/frontend" && npm install) || { echo "npm install failed"; exit 1; }
fi

# ── Install Python server deps ─────────────────────────
$PIP install -q fastapi uvicorn websockets 2>/dev/null || true

# ── Start backend (port 8000) ──────────────────────────
echo "Starting backend on :8000 ..."
(cd "$ROOT/frontend/server" && $PY -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload) &
BACKEND_PID=$!
sleep 2

if ! kill -0 $BACKEND_PID 2>/dev/null; then
  echo ""
  echo "ERROR: Backend failed to start."
  echo "  1. Make sure biomni is installed:  cd backend && pip install -e ."
  echo "  2. Make sure fastapi is installed: pip install fastapi uvicorn websockets"
  echo "  3. If using conda: conda activate treehacks26 && ./frontend/dev.sh"
  exit 1
fi

# ── Start frontend (port 5173) ─────────────────────────
echo "Starting frontend on :5173 ..."
(cd "$ROOT/frontend" && npx vite --host) &
FRONTEND_PID=$!
sleep 2

if ! kill -0 $FRONTEND_PID 2>/dev/null; then
  echo "ERROR: Frontend failed to start. Try: cd frontend && npm install"
  exit 1
fi

echo ""
echo "  ┌──────────────────────────────────────┐"
echo "  │  targetONCO running                   │"
echo "  │  Frontend:  http://localhost:5173      │"
echo "  │  API:       http://localhost:8000      │"
echo "  │  Press Ctrl+C to stop                  │"
echo "  └──────────────────────────────────────┘"
echo ""

# Wait for either process to exit
wait -n $BACKEND_PID $FRONTEND_PID 2>/dev/null || wait $BACKEND_PID $FRONTEND_PID 2>/dev/null
