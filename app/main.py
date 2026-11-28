from __future__ import annotations

from fastapi import FastAPI
from pydantic import BaseModel

from app.schema import connect, get_schema
from app.sql_agent import answer

app = FastAPI(title="Text-to-SQL", version="0.1.0")
conn = connect(":memory:")


class QueryRequest(BaseModel):
    question: str


@app.get("/health")
def health() -> dict:
    return {"ok": True, "service": "text-to-sql"}


@app.get("/schema")
def schema() -> dict:
    return {"schema": get_schema(conn)}


@app.post("/query")
def query(req: QueryRequest) -> dict:
    return answer(conn, req.question)
