import pathlib
import sqlite3
import sys

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from app import create_app  # noqa: E402


@pytest.fixture
def client(tmp_path):
    path = tmp_path / "test.db"
    conn = sqlite3.connect(path)
    conn.executescript((pathlib.Path(__file__).parent / "schema_sqlite.sql").read_text())
    conn.commit()
    conn.close()
    app = create_app(f"sqlite:///{path}")
    return app.test_client()
