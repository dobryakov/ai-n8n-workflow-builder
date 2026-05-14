#!/usr/bin/env python3
"""
Выдать ключ публичного API n8n без UI (через внутренний REST редактора).

Важно:
- Эндпоинты /rest/* ориентированы на редактор и могут меняться между версиями n8n.
- Ключ в ответе — JWT (поле rawApiKey), его подставляют в N8N_API_KEY для X-N8N-API-KEY.

Переменные окружения:
  N8N_BASE_URL           URL инстанса без завершающего слэша (по умолчанию http://127.0.0.1:15678)
  N8N_OWNER_EMAIL        Email владельца (обязательно)
  N8N_OWNER_PASSWORD     Пароль (обязательно)
  N8N_API_KEY_LABEL      Метка ключа (по умолчанию cursor-mcp-<время>-<случайно>)
  N8N_TRY_OWNER_SETUP    Если "1"/"true" — сначала POST /rest/owner/setup (только пустой инстанс)
  N8N_OWNER_FIRST_NAME   Имя для setup (вместе с LAST обязательны при N8N_TRY_OWNER_SETUP)
  N8N_OWNER_LAST_NAME
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
import uuid
import urllib.error
import urllib.request
from http.cookiejar import CookieJar


def _request(
    opener: urllib.request.OpenerDirector,
    base: str,
    method: str,
    path: str,
    body: dict | None = None,
) -> tuple[int, dict | list | str | None]:
    url = path if path.startswith("http") else f"{base}{path}"
    data = None if body is None else json.dumps(body).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        method=method,
        headers={"Content-Type": "application/json", "Accept": "application/json"},
    )
    try:
        with opener.open(req, timeout=60) as resp:
            raw = resp.read().decode("utf-8")
            status = resp.status
    except urllib.error.HTTPError as e:
        status = e.code
        raw = e.read().decode("utf-8", errors="replace")

    if not raw:
        return status, None
    try:
        return status, json.loads(raw)
    except json.JSONDecodeError:
        return status, raw


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--base-url", default=os.environ.get("N8N_BASE_URL", "http://127.0.0.1:15678"))
    p.add_argument("--email", default=os.environ.get("N8N_OWNER_EMAIL", ""))
    p.add_argument("--password", default=os.environ.get("N8N_OWNER_PASSWORD", ""))
    p.add_argument("--label", default=os.environ.get("N8N_API_KEY_LABEL", ""))
    args = p.parse_args()

    base = args.base_url.rstrip("/")
    email = args.email.strip()
    password = args.password
    label = (args.label or "").strip() or f"cursor-mcp-{time.strftime('%Y%m%d%H%M')}-{uuid.uuid4().hex[:8]}"
    if not email or not password:
        print("Задайте N8N_OWNER_EMAIL и N8N_OWNER_PASSWORD (или флаги --email / --password).", file=sys.stderr)
        return 2

    cj = CookieJar()
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))

    try_setup = os.environ.get("N8N_TRY_OWNER_SETUP", "").lower() in ("1", "true", "yes")
    if try_setup:
        fn = os.environ.get("N8N_OWNER_FIRST_NAME", "").strip()
        ln = os.environ.get("N8N_OWNER_LAST_NAME", "").strip()
        if not fn or not ln:
            print(
                "Для N8N_TRY_OWNER_SETUP нужны N8N_OWNER_FIRST_NAME и N8N_OWNER_LAST_NAME.",
                file=sys.stderr,
            )
            return 2
        st, body = _request(
            opener,
            base,
            "POST",
            "/rest/owner/setup",
            {
                "email": email,
                "firstName": fn,
                "lastName": ln,
                "password": password,
            },
        )
        if st == 200:
            print("Выполнен первичный /rest/owner/setup (сессия выдана).", file=sys.stderr)
        elif st == 400 and isinstance(body, dict) and "already setup" in str(body.get("message", "")):
            print("Владелец уже настроен — продолжаем вход по паролю.", file=sys.stderr)
        else:
            print(f"owner/setup не удался: HTTP {st} {body}", file=sys.stderr)
            return 1

    st, body = _request(
        opener,
        base,
        "POST",
        "/rest/login",
        {"emailOrLdapLoginId": email, "password": password},
    )
    if st != 200:
        print(f"Вход не удался: HTTP {st} {body}", file=sys.stderr)
        return 1

    st, scopes_body = _request(opener, base, "GET", "/rest/api-keys/scopes")
    if st != 200 or not isinstance(scopes_body, dict):
        print(f"Не удалось получить scopes: HTTP {st} {scopes_body}", file=sys.stderr)
        return 1
    scopes = scopes_body.get("data")
    if not isinstance(scopes, list) or not scopes:
        print(f"Неожиданный ответ scopes: {scopes_body}", file=sys.stderr)
        return 1

    st, created = _request(
        opener,
        base,
        "POST",
        "/rest/api-keys",
        {"label": label[:50], "expiresAt": None, "scopes": scopes},
    )
    if st != 200 or not isinstance(created, dict):
        print(f"Создание API-ключа не удалось: HTTP {st} {created}", file=sys.stderr)
        return 1
    data = created.get("data")
    if not isinstance(data, dict) or not data.get("rawApiKey"):
        print(f"Неожиданный ответ create api-key: {created}", file=sys.stderr)
        return 1

    key = data["rawApiKey"]
    print(
        "Скопируйте в .env (значение ключа только в stdout, одна строка):\n"
        f'  N8N_API_URL="{base}/api/v1"\n'
        "  N8N_API_KEY=<см. одну строку ниже в stdout>\n",
        file=sys.stderr,
    )
    print(key, flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
