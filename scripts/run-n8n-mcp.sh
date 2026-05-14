#!/usr/bin/env bash
# Запуск @leonardsellem/n8n-mcp-server с переменными из .env в корне репозитория.
# Cursor: вызывается из .cursor/mcp.json. Claude Code: выставляет CLAUDE_PROJECT_DIR.
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="${CLAUDE_PROJECT_DIR:-$(cd "${SCRIPT_DIR}/.." && pwd)}"
cd "$ROOT"
if [[ -f .env ]]; then
  set -a
  # shellcheck disable=SC1091
  source ".env"
  set +a
fi
: "${N8N_API_URL:?В .env задайте N8N_API_URL (например http://127.0.0.1:15678/api/v1)}"
: "${N8N_API_KEY:?В .env задайте N8N_API_KEY}"
exec npx -y @leonardsellem/n8n-mcp-server@0.1.8
