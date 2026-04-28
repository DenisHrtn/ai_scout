set -Eeuo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_DIR="$PROJECT_DIR/venv"
COMPOSE_FILE="$PROJECT_DIR/docker-compose.yml"
ENV_FILE="$PROJECT_DIR/.env"
LOG_DIR="$PROJECT_DIR/.runtime"
FASTAPI_LOG="$LOG_DIR/fastapi.log"
CLOUDFLARED_LOG="$LOG_DIR/cloudflared.log"

FASTAPI_PID=""
CLOUDFLARED_PID=""
CLOUDFLARE_URL=""
CLEANED_UP=0

mkdir -p "$LOG_DIR"

log() {
  printf "\033[1;34m[AI-Скаут]\033[0m %s\n" "$1"
}

fail() {
  printf "\033[1;31m[ОШИБКА]\033[0m %s\n" "$1" >&2
  exit 1
}

cleanup() {
  if [[ "$CLEANED_UP" -eq 1 ]]; then
    return
  fi
  CLEANED_UP=1

  printf "\n"
  log "Останавливаю процессы..."

  if [[ -n "${FASTAPI_PID:-}" ]] && kill -0 "$FASTAPI_PID" 2>/dev/null; then
    log "Останавливаю FastAPI (PID $FASTAPI_PID)"
    kill "$FASTAPI_PID" 2>/dev/null || true
  fi

  if [[ -n "${CLOUDFLARED_PID:-}" ]] && kill -0 "$CLOUDFLARED_PID" 2>/dev/null; then
    log "Останавливаю Cloudflare Tunnel (PID $CLOUDFLARED_PID)"
    kill "$CLOUDFLARED_PID" 2>/dev/null || true
  fi

  if command -v docker >/dev/null 2>&1; then
    log "Останавливаю n8n (docker compose down)"
    (cd "$PROJECT_DIR" && docker compose down) || true
  fi

  log "Готово. Все процессы остановлены."
}

trap cleanup SIGINT SIGTERM EXIT

require_command() {
  local command_name="$1"
  command -v "$command_name" >/dev/null 2>&1 || fail "Команда '$command_name' не найдена"
}

activate_venv() {
  [[ -f "$VENV_DIR/bin/activate" ]] || fail "Не найдено виртуальное окружение: $VENV_DIR"
  source "$VENV_DIR/bin/activate"
  log "Виртуальное окружение активировано"
}

seed_rag() {
  log "Обновляю RAG-базу..."
  (cd "$PROJECT_DIR" && python scripts/seed_more_data.py)
  log "RAG-база обновлена"
}

start_fastapi() {
  : > "$FASTAPI_LOG"
  log "Запускаю FastAPI..."
  (cd "$PROJECT_DIR" && python -m api.server > "$FASTAPI_LOG" 2>&1) &
  FASTAPI_PID=$!

  sleep 3
  if ! kill -0 "$FASTAPI_PID" 2>/dev/null; then
    printf "\n--- FastAPI log ---\n" >&2
    sed -n '1,160p' "$FASTAPI_LOG" >&2 || true
    fail "FastAPI не запустился"
  fi

  log "FastAPI запущен (PID $FASTAPI_PID), лог: $FASTAPI_LOG"
}

start_cloudflared_and_extract_url() {
  : > "$CLOUDFLARED_LOG"
  log "Запускаю Cloudflare Tunnel для n8n (localhost:5678)..."

  cloudflared tunnel --url http://localhost:5678 > "$CLOUDFLARED_LOG" 2>&1 &
  CLOUDFLARED_PID=$!

  local attempts=0
  local max_attempts=90

  while [[ "$attempts" -lt "$max_attempts" ]]; do
    if ! kill -0 "$CLOUDFLARED_PID" 2>/dev/null; then
      printf "\n--- cloudflared log ---\n" >&2
      sed -n '1,220p' "$CLOUDFLARED_LOG" >&2 || true
      fail "cloudflared завершился до получения URL"
    fi

    CLOUDFLARE_URL="$(
      grep -Eo 'https://[-a-zA-Z0-9]+(\.[-a-zA-Z0-9]+)*\.trycloudflare\.com' "$CLOUDFLARED_LOG" \
        | head -n 1 || true
    )"

    if [[ -n "$CLOUDFLARE_URL" ]]; then
      log "Cloudflare URL найден: $CLOUDFLARE_URL"
      return
    fi

    attempts=$((attempts + 1))
    sleep 1
  done

  printf "\n--- cloudflared log ---\n" >&2
  sed -n '1,220p' "$CLOUDFLARED_LOG" >&2 || true
  fail "Не удалось найти https://*.trycloudflare.com в логах cloudflared"
}

update_webhook_url() {
  [[ -n "$CLOUDFLARE_URL" ]] || fail "Cloudflare URL пустой"

  if [[ -f "$ENV_FILE" ]] && grep -q '^WEBHOOK_URL=' "$ENV_FILE"; then
    log "Обновляю WEBHOOK_URL в .env"
    sed -i.bak "s#^WEBHOOK_URL=.*#WEBHOOK_URL=$CLOUDFLARE_URL#" "$ENV_FILE"
    rm -f "$ENV_FILE.bak"
    return
  fi

  [[ -f "$COMPOSE_FILE" ]] || fail "Не найден docker-compose.yml: $COMPOSE_FILE"

  if grep -q 'WEBHOOK_URL=' "$COMPOSE_FILE"; then
    log "Обновляю WEBHOOK_URL в docker-compose.yml"
    sed -i.bak "s#WEBHOOK_URL=.*#WEBHOOK_URL=$CLOUDFLARE_URL#" "$COMPOSE_FILE"
    rm -f "$COMPOSE_FILE.bak"
    return
  fi

  log "WEBHOOK_URL не найден, добавляю environment в docker-compose.yml"
  python - "$COMPOSE_FILE" "$CLOUDFLARE_URL" <<'PY'
from pathlib import Path
import sys

compose_path = Path(sys.argv[1])
url = sys.argv[2]
text = compose_path.read_text()

needle = "    image: docker.n8n.io/n8nio/n8n:latest\n"
insert = (
    "    image: docker.n8n.io/n8nio/n8n:latest\n"
    "    environment:\n"
    f"      - WEBHOOK_URL={url}\n"
)

if needle not in text:
    raise SystemExit("Не удалось найти сервис n8n для вставки WEBHOOK_URL")

compose_path.write_text(text.replace(needle, insert, 1))
PY
}

start_n8n() {
  require_command docker

  log "Перезапускаю n8n через Docker Compose..."
  (cd "$PROJECT_DIR" && docker compose down)
  (cd "$PROJECT_DIR" && docker compose up -d)
  log "n8n запущен: http://localhost:5678"
}

main() {
  cd "$PROJECT_DIR"

  require_command cloudflared

  activate_venv
  require_command python
  seed_rag
  start_fastapi
  start_cloudflared_and_extract_url
  update_webhook_url
  start_n8n

  printf "\n Все системы запущены! FastAPI работает, Туннель открыт: %s\n" "$CLOUDFLARE_URL"
  printf "Нажмите Ctrl+C для остановки FastAPI, cloudflared и n8n.\n\n"

  while true; do
    sleep 3600 &
    wait $!
  done
}

main "$@"
