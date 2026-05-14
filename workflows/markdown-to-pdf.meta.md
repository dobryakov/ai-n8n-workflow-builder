---
schema_version: 1
slug: markdown-to-pdf
name: Markdown to PDF
summary: Webhook POST принимает JSON с полем markdown и отдаёт PDF через Gotenberg (Chromium) с оформлением из index.html.
status: active
tags: [markdown, pdf, gotenberg, webhook, document]
triggers: [webhook]
version: 1.0.1
updated: 2026-05-14
n8n_workflow_id: yzg1nrJt7Wh09x9R
n8n_instance_hint: local-docker-15678
env_refs: []
credentials_refs: []
mcp_agent: |
  Активировать workflow, затем POST на production webhook URL n8n:
  path `markdown-to-pdf`, тело JSON:
  {"markdown":"# Заголовок\n\nТекст **жирный**","title":"Отчёт","outputBasename":"report"}.
  Успех: ответ 200, Content-Type application/pdf, бинарный PDF.
  Ошибка валидации: 400, JSON с полями pipeline, error, message.
  Идентификатор в n8n: `yzg1nrJt7Wh09x9R`. Обновление из репозитория: `PUT` тело из `workflows/markdown-to-pdf.workflow.json` (без полей `id`, `active`, `meta` в теле запроса — см. правила проекта).
---

## Назначение

Конвертация Markdown в PDF с типографикой (заголовки, таблицы, код, цитаты) через [Gotenberg](https://gotenberg.dev/docs/convert-with-chromium/convert-markdown-to-pdf): в запрос уходит `index.html` с директивой `{{ toHTML "document.md" }}` и файл `document.md` с исходным Markdown.

## Входы и выходы

- **Вход:** `POST`, JSON в теле (как у стандартного webhook n8n — в ноде доступно `body`). Содержимое локального `.md` файла сначала читают с диска (или из репозитория) и передают в поле `markdown` как строку; отдельной загрузки файла в webhook этот сценарий не делает.
  - `markdown` (string, обязательно, не пустая строка после trim),
  - `title` (string, опционально) — `<title>` шаблона,
  - `outputBasename` (string, опционально) — имя файла без расширения для заголовка `Gotenberg-Output-Filename` и `Content-Disposition`.
- **Выход:** бинарный PDF или JSON с описанием ошибки (пустой `markdown`).

## Зависимости

- Сервис **Gotenberg 8** в той же Docker-сети, что и n8n, с именем хоста **`gotenberg`** (см. `docker-compose.yml`). Базовый URL зашит в ноде **PrepareHtmlMd** (`http://gotenberg:3000`), потому что в Code-ноде недоступен `$env` (ограничение task-runner n8n). Для другого хоста измените эту строку в редакторе workflow.

## Как тестировать

1. `docker compose up -d` (n8n + gotenberg).
2. Импортировать workflow в n8n, **активировать**.
3. Выполнить:
   `curl -sS -o /tmp/out.pdf -w "%{http_code}" -X POST http://127.0.0.1:15678/webhook/markdown-to-pdf -H "Content-Type: application/json" -d '{"markdown":"# Demo\n\nHello **world**.","title":"Demo","outputBasename":"demo"}'`
4. Ожидается код `200`, файл `/tmp/out.pdf` — валидный PDF (проверить `file /tmp/out.pdf`).

## Changelog

- 1.0.1 — убран `$env` из Code (ограничение task-runner n8n); базовый URL Gotenberg зашит как `http://gotenberg:3000`.
- 1.0.0 — первый вариант: Webhook → подготовка HTML/MD → Gotenberg → ответ PDF.
