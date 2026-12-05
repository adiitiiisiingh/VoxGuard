
import json
import sqlite3
from pathlib import Path
from threading import RLock
from datetime import datetime, timezone
from typing import Any


class AuditLogger:

    def __init__(self, db_path="voxguard.db"):

        self.db_path = str(db_path)
        self.lock = RLock()

        Path(self.db_path).parent.mkdir(
            parents=True,
            exist_ok=True
        )

        self._initialize_database()

    def _connect(self):

        connection = sqlite3.connect(
            self.db_path,
            timeout=30
        )

        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA busy_timeout = 30000")

        return connection

    def _initialize_database(self):

        with self.lock:
            with self._connect() as conn:

                conn.execute("""
                    CREATE TABLE IF NOT EXISTS audit_logs (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        call_id TEXT NOT NULL,
                        risk_score REAL NOT NULL,
                        risk_level TEXT NOT NULL,
                        total_violations INTEGER NOT NULL,
                        audit_result TEXT NOT NULL,
                        created_at TEXT NOT NULL
                    )
                """)

                conn.execute("""
                    CREATE INDEX IF NOT EXISTS idx_call_id
                    ON audit_logs(call_id)
                """)

    def log_result(
        self,
        call_id: str,
        risk_data: dict[str, Any],
        violations: list[dict[str, Any]]
    ):

        audit_result = json.dumps(
            violations,
            default=str
        )

        created_at = datetime.now(
            timezone.utc
        ).isoformat()

        with self.lock:
            with self._connect() as conn:

                cursor = conn.execute("""
                    INSERT INTO audit_logs (
                        call_id,
                        risk_score,
                        risk_level,
                        total_violations,
                        audit_result,
                        created_at
                    )
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (
                    call_id,
                    risk_data["risk_score"],
                    risk_data["risk_level"],
                    risk_data["total_violations"],
                    audit_result,
                    created_at
                ))

                return cursor.lastrowid

    def get_all_logs(self):

        with self.lock:
            with self._connect() as conn:

                rows = conn.execute("""
                    SELECT * FROM audit_logs
                    ORDER BY id DESC
                """).fetchall()

                return [dict(row) for row in rows]

    def get_call_logs(self, call_id):

        with self.lock:
            with self._connect() as conn:

                rows = conn.execute("""
                    SELECT * FROM audit_logs
                    WHERE call_id = ?
                    ORDER BY id DESC
                """, (call_id,)).fetchall()

                return [dict(row) for row in rows]
