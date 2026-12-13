"""Výstup generovania pre špecifikáciu BS-01 v1.1."""

import argparse
from contextlib import closing
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import math
from pathlib import Path
import re
import sqlite3


IDENTIFIER = re.compile(r"[A-Za-z0-9_-]{1,64}")
TIMESTAMP = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z")
MEASUREMENT_FIELDS = {"measurement_id", "device_id", "measured_at", "vibration_mm_s"}
MAX_BODY_BYTES = 4096


class RequestError(ValueError):
    def __init__(self, status, code):
        super().__init__(code)
        self.status = status
        self.code = code


def is_vibration(value):
    try:
        return type(value) in (float, int) and math.isfinite(value) and value >= 0
    except OverflowError:
        return False


def validate_measurement(data):
    if not isinstance(data, dict) or data.keys() != MEASUREMENT_FIELDS:
        raise RequestError(400, "invalid_measurement")
    for field in ("measurement_id", "device_id"):
        if not isinstance(data[field], str) or not IDENTIFIER.fullmatch(data[field]):
            raise RequestError(400, "invalid_measurement")
    timestamp = data["measured_at"]
    if not isinstance(timestamp, str) or not TIMESTAMP.fullmatch(timestamp):
        raise RequestError(400, "invalid_measurement")
    try:
        datetime.fromisoformat(timestamp)
    except ValueError as exc:
        raise RequestError(400, "invalid_measurement") from exc
    if not is_vibration(data["vibration_mm_s"]):
        raise RequestError(400, "invalid_measurement")


class MonitoringService:
    def __init__(self, database, limits):
        self.database = database
        if not isinstance(limits, dict) or not limits or any(
            not isinstance(device, str) or not IDENTIFIER.fullmatch(device)
            or not is_vibration(limit) or limit == 0
            for device, limit in limits.items()
        ):
            raise ValueError("Konfigurácia musí obsahovať platné ID a kladné konečné limity.")
        self.limits = dict(limits)
        with closing(sqlite3.connect(self.database)) as connection, connection:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS measurements (
                    sequence INTEGER PRIMARY KEY,
                    measurement_id TEXT NOT NULL UNIQUE,
                    device_id TEXT NOT NULL,
                    measured_at TEXT NOT NULL,
                    vibration_mm_s REAL NOT NULL,
                    above_limit INTEGER NOT NULL,
                    response TEXT NOT NULL
                )
            """)
            connection.execute("""
                CREATE INDEX IF NOT EXISTS device_sequence
                ON measurements (device_id, sequence DESC)
            """)

    def evaluate(self, data):
        validate_measurement(data)
        measurement_id = data["measurement_id"]
        device_id = data["device_id"]
        measured_at = data["measured_at"]
        value = float(data["vibration_mm_s"])
        with closing(sqlite3.connect(self.database)) as connection, connection:
            connection.row_factory = sqlite3.Row
            connection.execute("PRAGMA foreign_keys = ON")
            connection.execute("BEGIN IMMEDIATE")
            existing = connection.execute("""
                SELECT device_id, measured_at, vibration_mm_s, response
                FROM measurements WHERE measurement_id = ?
            """, (measurement_id,)).fetchone()
            if existing is not None:
                if existing[:3] != (device_id, measured_at, value):
                    raise RequestError(409, "measurement_conflict")
                return 200, json.loads(existing[3])

            return self.process_new(connection, data, value)

    def limit_for(self, connection, device_id):
        if device_id not in self.limits:
            raise RequestError(404, "unknown_device")
        return float(self.limits[device_id])

    def process_new(self, connection, data, value):
        measurement_id, device_id, measured_at = (
            data["measurement_id"], data["device_id"], data["measured_at"]
        )
        limit = self.limit_for(connection, device_id)
        above_limit = value > limit
        preceding_exceedances = 0
        if above_limit:
            recent = connection.execute("""
                SELECT above_limit FROM measurements
                WHERE device_id = ?
                ORDER BY sequence DESC LIMIT 3
            """, (device_id,)).fetchall()
            for (was_above_limit,) in recent:
                if not was_above_limit:
                    break
                preceding_exceedances += 1

        alert = None
        if above_limit and preceding_exceedances == 2:
            alert = {
                "alert_id": f"alert-{measurement_id}",
                "measurement_id": measurement_id,
                "device_id": device_id,
                "measured_at": measured_at,
                "vibration_mm_s": value,
                "limit_mm_s": limit,
                "description": "Vibrácie prekročili limit zariadenia trikrát po sebe.",
                "recommendation": "Preverte stav zariadenia a zaznamenajte zistenia.",
            }
        response = {"measurement_id": measurement_id, "above_limit": above_limit, "alert": alert}
        connection.execute("""
            INSERT INTO measurements
                (measurement_id, device_id, measured_at, vibration_mm_s, above_limit, response)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (measurement_id, device_id, measured_at, value, above_limit, json.dumps(response)))
        return 201, response


class MeasurementHandler(BaseHTTPRequestHandler):
    def do_POST(self):
        try:
            if self.path != "/measurements":
                raise RequestError(404, "unknown_endpoint")
            data = self.read_json()
            status, body = self.server.service.evaluate(data)
        except RequestError as exc:
            status, body = exc.status, {"error": exc.code}
        self.send_json(status, body)

    def read_json(self):
        if self.headers.get_content_type() != "application/json":
            raise RequestError(415, "unsupported_media_type")
        raw_length = self.headers.get("Content-Length", "")
        if not re.fullmatch(r"[0-9]{1,10}", raw_length):
            raise RequestError(400, "invalid_measurement")
        length = int(raw_length)
        if length > MAX_BODY_BYTES:
            raise RequestError(413, "body_too_large")
        try:
            return json.loads(self.rfile.read(length).decode("utf-8"))
        except (ValueError, RecursionError) as exc:
            raise RequestError(400, "invalid_measurement") from exc

    def send_json(self, status, body):
        payload = json.dumps(body, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)


class MeasurementServer(ThreadingHTTPServer):
    def __init__(self, service, port):
        self.service = service
        super().__init__(("127.0.0.1", port), MeasurementHandler)


def main():
    parser = argparse.ArgumentParser(description="Lokálne API výseku BS-01.")
    parser.add_argument("--db", type=Path, required=True)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    limits = json.loads(args.config.read_text(encoding="utf-8"))
    with MeasurementServer(MonitoringService(args.db, limits), args.port) as server:
        print(f"BS-01 počúva na http://127.0.0.1:{server.server_port}", flush=True)
        server.serve_forever()


if __name__ == "__main__":
    main()
