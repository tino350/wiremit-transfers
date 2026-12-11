"""Tiny DB layer. PostgreSQL in production, SQLite for fast local tests."""
import os
import sqlite3


class Database:
    def __init__(self, url: str):
        self.url = url
        self.is_sqlite = url.startswith("sqlite")

    def connect(self):
        if self.is_sqlite:
            conn = sqlite3.connect(self.url.replace("sqlite:///", "", 1))
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA foreign_keys = ON")
            return conn
        import psycopg
        from psycopg.rows import dict_row
        return psycopg.connect(self.url, row_factory=dict_row, connect_timeout=3)

    def run(self, sql, params=(), fetch="all"):
        """Run one statement in its own transaction. Use ? placeholders."""
        if not self.is_sqlite:
            sql = sql.replace("?", "%s")
        conn = self.connect()
        try:
            cur = conn.execute(sql, params)
            rows = [dict(r) for r in cur.fetchall()] if cur.description else []
            conn.commit()
            return rows if fetch == "all" else (rows[0] if rows else None)
        finally:
            conn.close()


def database_url() -> str:
    url = os.getenv("DATABASE_URL")
    if url:
        return url
    return "postgresql://{u}:{p}@{h}:{port}/{d}".format(
        u=os.getenv("POSTGRES_USER", "wiremit"),
        p=os.getenv("POSTGRES_PASSWORD", ""),
        h=os.getenv("POSTGRES_HOST", "localhost"),
        port=os.getenv("POSTGRES_PORT", "5432"),
        d=os.getenv("POSTGRES_DB", "wiremit"),
    )
