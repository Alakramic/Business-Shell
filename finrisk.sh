#!/usr/bin/env bash
# =============================================================================
# Business Shell — Gestor de Servicios (Backend FastAPI + Frontend Next.js)
# Uso: ./finrisk.sh {start [--prod]|stop|restart [--prod]|status|logs|test|setup}
# =============================================================================

set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND_DIR="$ROOT_DIR/backend"
FRONTEND_DIR="$ROOT_DIR/frontend"
RUN_DIR="$ROOT_DIR/.run"

BACKEND_PID_FILE="$RUN_DIR/backend.pid"
FRONTEND_PID_FILE="$RUN_DIR/frontend.pid"
MOCK_PID_FILE="$RUN_DIR/mock_spark.pid"
BACKEND_LOG="$RUN_DIR/backend.log"
FRONTEND_LOG="$RUN_DIR/frontend.log"
MOCK_LOG="$RUN_DIR/mock_spark.log"

BACKEND_HOST="${FINRISK_BACKEND_HOST:-127.0.0.1}"
BACKEND_PORT="${FINRISK_BACKEND_PORT:-8000}"
FRONTEND_HOST="${FINRISK_FRONTEND_HOST:-127.0.0.1}"
FRONTEND_PORT="${FINRISK_FRONTEND_PORT:-3000}"
MOCK_HOST="${FINRISK_MOCK_HOST:-127.0.0.1}"
MOCK_PORT="${FINRISK_MOCK_PORT:-8001}"

# Colores ANSI (desactivados si no hay TTY)
if [ -t 1 ]; then
  C_BLUE='\033[1;34m'
  C_GREEN='\033[1;32m'
  C_YELLOW='\033[1;33m'
  C_RED='\033[1;31m'
  C_RESET='\033[0m'
else
  C_BLUE='' C_GREEN='' C_YELLOW='' C_RED='' C_RESET=''
fi

info()  { echo -e "${C_BLUE}[BusinessShell]${C_RESET} $*"; }
ok()    { echo -e "${C_GREEN}[  OK   ]${C_RESET} $*"; }
warn()  { echo -e "${C_YELLOW}[ AVISO ]${C_RESET} $*"; }
err()   { echo -e "${C_RED}[ ERROR ]${C_RESET} $*" >&2; }

mkdir -p "$RUN_DIR"

is_pid_alive() {
  local pid_file="$1"
  if [ -f "$pid_file" ]; then
    local pid
    pid="$(cat "$pid_file" 2>/dev/null || true)"
    if [[ "$pid" =~ ^[0-9]+$ ]] && kill -0 "$pid" 2>/dev/null; then
      return 0
    fi
  fi
  return 1
}

wait_for_url() {
  local name="$1"
  local url="$2"
  local retries="${3:-30}"
  local i
  for ((i = 1; i <= retries; i++)); do
    if curl -sf --max-time 2 "$url" >/dev/null 2>&1; then
      return 0
    fi
    sleep 0.5
  done
  err "$name no respondió a tiempo en $url"
  return 1
}

ensure_setup() {
  if [ ! -x "$BACKEND_DIR/.venv/bin/uvicorn" ]; then
    info "Preparando entorno virtual de Python en backend/.venv..."
    python3 -m venv "$BACKEND_DIR/.venv"
    "$BACKEND_DIR/.venv/bin/pip" install -q -r "$BACKEND_DIR/requirements.txt"
    ok "Dependencias de backend instaladas."
  fi

  if [ ! -d "$FRONTEND_DIR/node_modules" ]; then
    info "Instalando dependencias de Node.js en frontend/..."
    (cd "$FRONTEND_DIR" && npm install)
    ok "Dependencias de frontend instaladas."
  fi
}

start_backend() {
  local mode="$1"
  if is_pid_alive "$BACKEND_PID_FILE"; then
    warn "Backend ya está encendido (PID $(cat "$BACKEND_PID_FILE"))."
    return 0
  fi
  rm -f "$BACKEND_PID_FILE"

  info "Iniciando Backend FastAPI en http://${BACKEND_HOST}:${BACKEND_PORT} (modo: ${mode})..."
  : > "$BACKEND_LOG"
  if [ "$mode" = "prod" ]; then
    (
      cd "$BACKEND_DIR"
      setsid "$BACKEND_DIR/.venv/bin/uvicorn" src.api.main:app \
        --host "$BACKEND_HOST" --port "$BACKEND_PORT" \
        </dev/null >>"$BACKEND_LOG" 2>&1 &
      echo $! > "$BACKEND_PID_FILE"
    )
  else
    (
      cd "$BACKEND_DIR"
      setsid "$BACKEND_DIR/.venv/bin/uvicorn" src.api.main:app \
        --reload --host "$BACKEND_HOST" --port "$BACKEND_PORT" \
        </dev/null >>"$BACKEND_LOG" 2>&1 &
      echo $! > "$BACKEND_PID_FILE"
    )
  fi

  if wait_for_url "Backend FastAPI" "http://${BACKEND_HOST}:${BACKEND_PORT}/api/health" 30; then
    ok "Backend operativo -> http://${BACKEND_HOST}:${BACKEND_PORT}/docs (PID $(cat "$BACKEND_PID_FILE"))"
  else
    err "Revisa los logs en $BACKEND_LOG"
    return 1
  fi
}

start_frontend() {
  local mode="$1"
  if is_pid_alive "$FRONTEND_PID_FILE"; then
    warn "Frontend ya está encendido (PID $(cat "$FRONTEND_PID_FILE"))."
    return 0
  fi
  rm -f "$FRONTEND_PID_FILE"

  if [ "$mode" = "prod" ] && [ ! -f "$FRONTEND_DIR/.next/BUILD_ID" ]; then
    info "Compilando build de producción de Next.js..."
    (cd "$FRONTEND_DIR" && npm run build)
  fi

  info "Iniciando Frontend Next.js en http://${FRONTEND_HOST}:${FRONTEND_PORT} (modo: ${mode})..."
  : > "$FRONTEND_LOG"
  if [ "$mode" = "prod" ]; then
    (
      cd "$FRONTEND_DIR"
      NEXT_PUBLIC_API_URL="http://${BACKEND_HOST}:${BACKEND_PORT}" \
        setsid npx next start -H "$FRONTEND_HOST" -p "$FRONTEND_PORT" \
        </dev/null >>"$FRONTEND_LOG" 2>&1 &
      echo $! > "$FRONTEND_PID_FILE"
    )
  else
    (
      cd "$FRONTEND_DIR"
      NEXT_PUBLIC_API_URL="http://${BACKEND_HOST}:${BACKEND_PORT}" \
        setsid npx next dev -H "$FRONTEND_HOST" -p "$FRONTEND_PORT" \
        </dev/null >>"$FRONTEND_LOG" 2>&1 &
      echo $! > "$FRONTEND_PID_FILE"
    )
  fi

  if wait_for_url "Frontend Next.js" "http://${FRONTEND_HOST}:${FRONTEND_PORT}/" 40; then
    ok "Frontend operativo -> http://${FRONTEND_HOST}:${FRONTEND_PORT} (PID $(cat "$FRONTEND_PID_FILE"))"
  else
    err "Revisa los logs en $FRONTEND_LOG"
    return 1
  fi
}

stop_service() {
  local name="$1"
  local pid_file="$2"

  if ! is_pid_alive "$pid_file"; then
    rm -f "$pid_file"
    info "$name ya estaba apagado."
    return 0
  fi

  local pid
  pid="$(cat "$pid_file")"
  info "Deteniendo $name (PID $pid)..."

  # Detener todo el grupo de procesos creado por setsid (incluyendo hijos/nietos de uvicorn y next)
  kill -TERM -- "-$pid" 2>/dev/null || kill -TERM "$pid" 2>/dev/null || true

  local i
  for ((i = 1; i <= 20; i++)); do
    if ! kill -0 "$pid" 2>/dev/null; then
      break
    fi
    sleep 0.2
  done

  if kill -0 "$pid" 2>/dev/null; then
    warn "$name no respondió a SIGTERM; forzando SIGKILL..."
    kill -KILL -- "-$pid" 2>/dev/null || kill -KILL "$pid" 2>/dev/null || true
  fi

  rm -f "$pid_file"
  ok "$name detenido."
}

start_mock() {
  if is_pid_alive "$MOCK_PID_FILE"; then
    warn "Spark Mock ya está encendido (PID $(cat "$MOCK_PID_FILE"))."
    return 0
  fi
  rm -f "$MOCK_PID_FILE"

  info "Iniciando Spark Mock API en http://${MOCK_HOST}:${MOCK_PORT}..."
  : > "$MOCK_LOG"
  (
    cd "$BACKEND_DIR"
    FINRISK_API_URL="http://${BACKEND_HOST}:${BACKEND_PORT}" \
      setsid "$BACKEND_DIR/.venv/bin/uvicorn" src.mock_spark:mock_app \
      --host "$MOCK_HOST" --port "$MOCK_PORT" \
      </dev/null >>"$MOCK_LOG" 2>&1 &
    echo $! > "$MOCK_PID_FILE"
  )

  if wait_for_url "Spark Mock API" "http://${MOCK_HOST}:${MOCK_PORT}/mock/events" 20; then
    ok "Spark Mock operativo -> http://${MOCK_HOST}:${MOCK_PORT} (PID $(cat "$MOCK_PID_FILE"))"
  else
    err "Revisa los logs en $MOCK_LOG"
    return 1
  fi
}

cmd_start() {
  local mode="dev"
  local with_mock=0
  for arg in "$@"; do
    case "$arg" in
      --prod) mode="prod" ;;
      --mock) with_mock=1 ;;
    esac
  done
  ensure_setup
  start_backend "$mode"
  start_frontend "$mode"
  if [ "$with_mock" -eq 1 ]; then
    start_mock
  fi
  echo ""
  ok "Business Shell listo:"
  echo "   Dashboard Web : http://${FRONTEND_HOST}:${FRONTEND_PORT}"
  echo "   API Swagger   : http://${BACKEND_HOST}:${BACKEND_PORT}/docs"
  if [ "$with_mock" -eq 1 ]; then
    echo "   Alertas Mock  : http://${MOCK_HOST}:${MOCK_PORT}"
  fi
  echo "   Logs          : ./finrisk.sh logs"
  echo "   Apagar todo   : ./finrisk.sh stop"
}

cmd_stop() {
  stop_service "Simulador de Alertas" "$MOCK_PID_FILE"
  stop_service "Frontend Next.js" "$FRONTEND_PID_FILE"
  stop_service "Backend FastAPI" "$BACKEND_PID_FILE"
}

cmd_status() {
  echo "=== Estado de Business Shell ==="
  if is_pid_alive "$BACKEND_PID_FILE"; then
    local bpid
    bpid="$(cat "$BACKEND_PID_FILE")"
    if curl -sf --max-time 2 "http://${BACKEND_HOST}:${BACKEND_PORT}/api/health" >/dev/null 2>&1; then
      ok "Backend    : ACTIVO (PID $bpid) -> http://${BACKEND_HOST}:${BACKEND_PORT}"
    else
      warn "Backend    : PROCESO VIVO (PID $bpid), pero /api/health no responde"
    fi
  else
    echo "   Backend    : APAGADO"
  fi

  if is_pid_alive "$FRONTEND_PID_FILE"; then
    local fpid
    fpid="$(cat "$FRONTEND_PID_FILE")"
    if curl -sf --max-time 2 "http://${FRONTEND_HOST}:${FRONTEND_PORT}/" >/dev/null 2>&1; then
      ok "Frontend   : ACTIVO (PID $fpid) -> http://${FRONTEND_HOST}:${FRONTEND_PORT}"
    else
      warn "Frontend   : PROCESO VIVO (PID $fpid), pero el puerto $FRONTEND_PORT no responde"
    fi
  else
    echo "   Frontend   : APAGADO"
  fi

  if is_pid_alive "$MOCK_PID_FILE"; then
    local mpid
    mpid="$(cat "$MOCK_PID_FILE")"
    if curl -sf --max-time 2 "http://${MOCK_HOST}:${MOCK_PORT}/mock/events" >/dev/null 2>&1; then
      ok "Alertas    : ACTIVO (PID $mpid) -> http://${MOCK_HOST}:${MOCK_PORT}"
    else
      warn "Alertas    : PROCESO VIVO (PID $mpid), pero el puerto $MOCK_PORT no responde"
    fi
  else
    echo "   Alertas    : APAGADO"
  fi
}

cmd_logs() {
  local target="${1:-all}"
  case "$target" in
    backend)
      [ -f "$BACKEND_LOG" ] || { warn "Aún no existen logs del backend."; return 0; }
      tail -n 60 -f "$BACKEND_LOG"
      ;;
    frontend)
      [ -f "$FRONTEND_LOG" ] || { warn "Aún no existen logs del frontend."; return 0; }
      tail -n 60 -f "$FRONTEND_LOG"
      ;;
    all)
      touch "$BACKEND_LOG" "$FRONTEND_LOG"
      tail -n 40 -f "$BACKEND_LOG" "$FRONTEND_LOG"
      ;;
    *)
      err "Opción de logs inválida: '$target'. Usa: backend | frontend | all"
      return 1
      ;;
  esac
}

cmd_test() {
  ensure_setup
  info "Ejecutando pruebas unitarias e integración del backend (pytest)..."
  (cd "$BACKEND_DIR" && "$BACKEND_DIR/.venv/bin/pytest" -v)
  info "Verificando tipos TypeScript del frontend (tsc --noEmit)..."
  (cd "$FRONTEND_DIR" && npx tsc --noEmit)
  ok "Todas las validaciones QA pasaron correctamente."
}

cmd_help() {
  cat <<'EOF'
Business Shell — Script de Gestión Automática

Uso:
  ./finrisk.sh start            Enciende backend (:8000) y frontend (:3000) en modo desarrollo
  ./finrisk.sh start --prod     Enciende en modo producción (recomendado para la defensa oral)
  ./finrisk.sh start --mock     Enciende también el Simulador de Alertas Externas (:8001)
  ./finrisk.sh stop             Apaga todos los servicios activos
  ./finrisk.sh restart [--prod] Reinicia ambos servicios
  ./finrisk.sh status           Muestra estado, PID y salud HTTP de cada servicio
  ./finrisk.sh logs [servicio]  Muestra logs en vivo (all | backend | frontend)
  ./finrisk.sh test             Ejecuta pytest (backend) y tsc --noEmit (frontend)
  ./finrisk.sh setup            Instala/verifica entornos de Python y Node.js

Variables opcionales:
  FINRISK_BACKEND_PORT=8000  FINRISK_FRONTEND_PORT=3000
EOF
}

ACTION="${1:-help}"
shift || true

case "$ACTION" in
  start)   cmd_start "$@" ;;
  stop)    cmd_stop ;;
  restart) cmd_stop; cmd_start "$@" ;;
  status)  cmd_status ;;
  logs)    cmd_logs "$@" ;;
  test)    cmd_test ;;
  setup)   ensure_setup; ok "Entornos listos." ;;
  help|-h|--help) cmd_help ;;
  *)
    err "Comando desconocido: '$ACTION'"
    cmd_help
    exit 1
    ;;
esac
