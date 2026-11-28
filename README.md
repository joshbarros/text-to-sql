# Text-to-SQL

A **safe** Text-to-SQL agent: natural language → one validated `SELECT` over SQLite.

![license](https://img.shields.io/badge/license-MIT-blue)
![python](https://img.shields.io/badge/python-3.11%2B-blue)
![CI](https://github.com/joshbarros/text-to-sql/actions/workflows/ci.yml/badge.svg)

## Why

Letting an LLM write SQL against your database is powerful and dangerous. This agent does the boring safety part: it introspects the schema, asks the model for **one** query, and **rejects anything that isn't a read-only `SELECT`/`WITH`** before executing it.

## Safety guard

`is_safe_sql` allows exactly one `SELECT`/`WITH` statement and blocks `INSERT`, `UPDATE`, `DELETE`, `DROP`, `ALTER`, `PRAGMA`, `ATTACH`, and multi-statement input. No exceptions.

## API

| Method | Path | Purpose |
|--------|------|---------|
| GET | `/health` | liveness |
| GET | `/schema` | the SQLite schema |
| POST | `/query` | `{question}` → `{sql, columns, rows}` |

## Run

```bash
cp .env.example .env   # add OPENROUTER_API_KEY
uv run uvicorn app.main:app --reload --port 8000
curl -X POST localhost:8000/query -H 'content-type: application/json' \
  -d '{"question":"Which department has the highest average salary?"}'
```

The sample DB (departments + employees) is created and seeded on startup.
