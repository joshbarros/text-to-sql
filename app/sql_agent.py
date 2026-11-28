from __future__ import annotations

import re
import sqlite3

import httpx

from app.config import settings
from app.schema import get_schema

_FORBIDDEN = re.compile(
    r"\b(drop|delete|update|insert|alter|attach|detach|pragma|create|replace|vacuum|grant)\b",
    re.IGNORECASE,
)


def is_safe_sql(sql: str) -> bool:
    """Allow a single read-only SELECT/WITH statement only."""
    s = sql.strip().rstrip(";").strip()
    if not s or ";" in s:
        return False
    if not re.match(r"^(select|with)\b", s, re.IGNORECASE):
        return False
    return _FORBIDDEN.search(s) is None


def extract_sql(text: str) -> str:
    m = re.search(r"```(?:sql)?\s*(.*?)```", text, re.DOTALL)
    sql = m.group(1) if m else text
    return sql.strip().rstrip(";").strip()


def generate_sql(question: str, schema: str) -> str:
    prompt = (
        f"Schema:\n{schema}\n\n"
        f"Write ONE SQLite SELECT statement that answers the question: {question}\n"
        "Return only the SQL, no explanation."
    )
    with httpx.Client(timeout=30) as client:
        resp = client.post(
            f"{settings.openrouter_base}/chat/completions",
            headers={
                "authorization": f"Bearer {settings.openrouter_api_key}",
                "content-type": "application/json",
            },
            json={
                "model": settings.openrouter_model,
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0,
            },
        )
        resp.raise_for_status()
        return extract_sql(resp.json()["choices"][0]["message"]["content"])


def answer(conn: sqlite3.Connection, question: str) -> dict:
    if not settings.llm_enabled:
        return {
            "error": "LLM not configured (set OPENROUTER_API_KEY)",
            "mode": "fallback",
        }

    try:
        sql = generate_sql(question, get_schema(conn))
    except Exception as exc:  # noqa: BLE001
        return {"error": f"generation failed: {type(exc).__name__}", "mode": "error"}

    if not is_safe_sql(sql):
        return {
            "error": "generated SQL was rejected by the safety guard",
            "sql": sql,
            "mode": "error",
        }

    try:
        cur = conn.execute(sql)
        rows = [dict(r) for r in cur.fetchmany(50)]
        columns = [d[0] for d in cur.description] if cur.description else []
        return {
            "sql": sql,
            "columns": columns,
            "rows": rows,
            "row_count": len(rows),
            "mode": "llm",
        }
    except Exception as exc:  # noqa: BLE001
        return {
            "sql": sql,
            "error": f"execution failed: {type(exc).__name__}: {exc}",
            "mode": "error",
        }
