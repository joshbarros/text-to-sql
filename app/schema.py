from __future__ import annotations

import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS departments (id INTEGER PRIMARY KEY, name TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS employees (
  id INTEGER PRIMARY KEY, name TEXT NOT NULL, dept_id INTEGER,
  salary INTEGER, hired_year INTEGER
);
"""

SEED_DEPTS = "INSERT INTO departments (id, name) VALUES (1,'Engineering'),(2,'Sales'),(3,'Support');"
SEED_EMPS = (
    "INSERT INTO employees (id,name,dept_id,salary,hired_year) VALUES "
    "(1,'Ada',1,220000,2019),(2,'Linus',1,180000,2021),(3,'Grace',2,150000,2020),"
    "(4,'Alan',3,120000,2022),(5,'Margaret',1,200000,2018),(6,'Barbara',2,160000,2023);"
)


def connect(path: str = ":memory:") -> sqlite3.Connection:
    conn = sqlite3.connect(path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    init_db(conn)
    return conn


def init_db(conn: sqlite3.Connection) -> None:
    conn.executescript(SCHEMA)
    if conn.execute("SELECT COUNT(*) FROM employees").fetchone()[0] == 0:
        conn.execute(SEED_DEPTS)
        conn.execute(SEED_EMPS)
        conn.commit()


def get_schema(conn: sqlite3.Connection) -> str:
    rows = conn.execute(
        "SELECT sql FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
    ).fetchall()
    return "\n".join(r[0] for r in rows if r[0])
