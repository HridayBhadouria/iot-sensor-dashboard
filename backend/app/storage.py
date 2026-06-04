"""SQLite storage for sensor readings.

A thin wrapper around sqlite3 so the API layer never touches SQL. Connections
are opened per call, which is simple and safe for a single-process service.
"""

from __future__ import annotations

import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from .config import DATABASE_PATH
from .models import Reading, ReadingIn, SensorStat


class Storage:
    def __init__(self, db_path: str | Path = DATABASE_PATH) -> None:
        self.db_path = str(db_path)
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS readings (
                    id          INTEGER PRIMARY KEY AUTOINCREMENT,
                    device_id   TEXT    NOT NULL,
                    sensor      TEXT    NOT NULL,
                    value       REAL    NOT NULL,
                    unit        TEXT    NOT NULL DEFAULT '',
                    recorded_at TEXT    NOT NULL
                )
                """
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_readings_sensor ON readings(sensor)"
            )

    def add(self, reading: ReadingIn) -> Reading:
        # Naive UTC ISO string; the frontend treats timestamps as UTC.
        recorded_at = datetime.now(timezone.utc).replace(tzinfo=None).isoformat()
        with self._connect() as conn:
            cur = conn.execute(
                "INSERT INTO readings (device_id, sensor, value, unit, recorded_at)"
                " VALUES (?, ?, ?, ?, ?)",
                (reading.device_id, reading.sensor, reading.value, reading.unit, recorded_at),
            )
            new_id = cur.lastrowid
        return Reading(id=new_id, recorded_at=recorded_at, **reading.model_dump())

    def latest(self, limit: int = 50, sensor: str | None = None) -> list[Reading]:
        query = "SELECT * FROM readings"
        params: list[object] = []
        if sensor:
            query += " WHERE sensor = ?"
            params.append(sensor)
        query += " ORDER BY id DESC LIMIT ?"
        params.append(limit)
        with self._connect() as conn:
            rows = conn.execute(query, params).fetchall()
        return [_row_to_reading(r) for r in rows]

    def stats(self) -> list[SensorStat]:
        """One aggregate row per sensor type seen so far."""
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT sensor,
                       COUNT(*)  AS count,
                       MIN(value) AS minimum,
                       MAX(value) AS maximum,
                       AVG(value) AS average
                FROM readings
                GROUP BY sensor
                ORDER BY sensor
                """
            ).fetchall()

        result: list[SensorStat] = []
        for row in rows:
            sensor = row["sensor"]
            latest = self.latest(limit=1, sensor=sensor)
            alerts = sum(1 for r in self.latest(limit=10_000, sensor=sensor) if r.alert)
            result.append(
                SensorStat(
                    sensor=sensor,
                    count=row["count"],
                    latest=latest[0].value if latest else None,
                    minimum=row["minimum"],
                    maximum=row["maximum"],
                    average=round(row["average"], 2) if row["average"] is not None else None,
                    alerts=alerts,
                )
            )
        return result

    def count(self) -> int:
        with self._connect() as conn:
            return conn.execute("SELECT COUNT(*) FROM readings").fetchone()[0]


def _row_to_reading(row: sqlite3.Row) -> Reading:
    return Reading(
        id=row["id"],
        device_id=row["device_id"],
        sensor=row["sensor"],
        value=row["value"],
        unit=row["unit"],
        recorded_at=row["recorded_at"],
    )
