---
schema_version: 1
slug: example1
name: Example1
summary: Webhook POST принимает непустую строку input; в ответе message = "<input> passed".
status: active
tags: [example, smoke-test, webhook]
triggers: [webhook]
version: 1.1.0
updated: 2026-05-14
n8n_workflow_id: TeeK08vmyNbKmoyB
n8n_instance_hint: local-docker-15678
mcp_agent: |
  POST http://127.0.0.1:15678/webhook/example1 с JSON {"input":"<строка>"}.
  Для непустой строки: {"message":"<строка> passed","received":"<строка>"}.
  Пустая строка: {"message":"expected non-empty input","received":""}.
---

## Назначение

Учебный webhook: эхо-проверка — к принятой строке добавляется суффикс ` passed` в поле `message`.

## Входы и выходы

- **Вход:** POST, JSON `{"input": "<строка>"}` (допускается query `?input=test` для GET, если включите метод в ноде отдельно; сейчас только POST в теле/query через тело).
- **Выход:** JSON `message`, `received`; пустой `input` — отдельное сообщение об ошибке.

## Как тестировать

1. Workflow должен быть **active**.
2. `curl -sS -X POST http://127.0.0.1:15678/webhook/example1 -H "Content-Type: application/json" -d '{"input":"xxx"}'`

## Changelog

- 1.1.0 — для любой непустой строки `message` = `<input> passed`.
- 1.0.0 — первая версия; импорт в n8n, id `TeeK08vmyNbKmoyB`, webhook проверен.
