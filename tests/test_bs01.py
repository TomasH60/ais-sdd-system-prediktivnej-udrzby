"""Akceptačné testy špecifikácie BS-01 v1.1."""

from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from http import HTTPStatus
from http.client import HTTPConnection
import json
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
from threading import Thread
import unittest

from src.bs01 import MeasurementServer, MonitoringService, RequestError


LIMITS = {"CNC-ISEL": 4.5, "CNC-KONNECNY": 7.0}


def measurement(number=1, value=5.0, device="CNC-ISEL", **overrides):
    data = {
        "measurement_id": f"M-{number}",
        "device_id": device,
        "measured_at": f"2026-12-13T10:00:{number:02}Z",
        "vibration_mm_s": value,
    }
    data.update(overrides)
    return data


class MeasurementTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.database = Path(tmp.name) / "monitoring.sqlite3"
        self.service = MonitoringService(self.database, LIMITS)

    def test_at_or_below_limit(self):
        for number, value in enumerate((0, 4.0, 4.5), 1):
            with self.subTest(value=value):
                self.assertEqual(self.service.evaluate(measurement(number, value)), (201, {
                    "measurement_id": f"M-{number}", "above_limit": False, "alert": None,
                }))

    def test_alert_matches_trigger(self):
        for number in (1, 2):
            self.service.evaluate(measurement(number))
        data = measurement(3)
        status, result = self.service.evaluate(data)
        self.assertEqual(status, 201)
        self.assertTrue(result["above_limit"])
        alert = result["alert"]
        self.assertEqual(alert["alert_id"], "alert-M-3")
        for field in data:
            self.assertEqual(alert[field], data[field])
        self.assertEqual(alert["limit_mm_s"], 4.5)
        self.assertTrue(alert["description"])
        self.assertTrue(alert["recommendation"])

    def test_invalid_measurement(self):
        for data in (
            {}, [], measurement(value=-1), measurement(value=True), measurement(value="5"),
            measurement(value=float("nan")), measurement(value=float("inf")),
            measurement(value=10 ** 400), measurement(measured_at="2026-02-30T00:00:00Z"),
            measurement(measured_at="2026-12-13T10:00:00+00:00"), measurement(extra=1),
            measurement(measurement_id=""),
        ):
            with self.subTest(data=data), self.assertRaises(RequestError) as error:
                self.service.evaluate(data)
            self.assertEqual((error.exception.status, error.exception.code), (400, "invalid_measurement"))
        with closing(sqlite3.connect(self.database)) as connection:
            self.assertEqual(connection.execute("SELECT COUNT(*) FROM measurements").fetchone()[0], 0)

    def test_unknown_device(self):
        with self.assertRaises(RequestError) as error:
            self.service.evaluate(measurement(device="UNKNOWN"))
        self.assertEqual((error.exception.status, error.exception.code), (404, "unknown_device"))
        self.assertEqual(self.service.evaluate(measurement())[0], 201)

    def test_device_specific_limits(self):
        _, first = self.service.evaluate(measurement())
        _, second = self.service.evaluate(measurement(2, device="CNC-KONNECNY"))
        self.assertTrue(first["above_limit"])
        self.assertFalse(second["above_limit"])

    def test_duplicate_and_conflict_after_restart(self):
        data = measurement()
        _, original = self.service.evaluate(data)
        restarted = MonitoringService(self.database, LIMITS)
        self.assertEqual(restarted.evaluate(data), (200, original))
        with self.assertRaises(RequestError) as error:
            restarted.evaluate(measurement(value=6))
        self.assertEqual((error.exception.status, error.exception.code), (409, "measurement_conflict"))
        self.assertEqual(restarted.evaluate(data), (200, original))

    def test_concurrent_retries(self):
        with ThreadPoolExecutor(max_workers=2) as pool:
            outcomes = list(pool.map(self.service.evaluate, [measurement(), measurement()]))
        self.assertEqual(sorted(status for status, _ in outcomes), [200, 201])
        self.assertEqual(outcomes[0][1], outcomes[1][1])

class HTTPTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        service = MonitoringService(Path(tmp.name) / "http.sqlite3", LIMITS)
        server = MeasurementServer(service, 0)
        self.addCleanup(server.server_close)
        worker = Thread(target=server.serve_forever, kwargs={"poll_interval": 0.01})
        worker.start()
        self.addCleanup(worker.join)
        self.addCleanup(server.shutdown)
        self.address, self.port = server.server_address

    def post(self, payload, media_type="application/json", path="/measurements"):
        with closing(HTTPConnection("127.0.0.1", self.port, timeout=5)) as client:
            client.request("POST", path, payload, {"Content-Type": media_type})
            response = client.getresponse()
            self.assertEqual(response.getheader("Content-Type"), "application/json; charset=utf-8")
            return response.status, json.loads(response.read())

    def test_loopback_binding(self):
        self.assertEqual(self.address, "127.0.0.1")

    def test_http_success_and_replay(self):
        payload = json.dumps(measurement())
        created, result = self.post(payload)
        self.assertEqual(created, HTTPStatus.CREATED)
        self.assertEqual(result["measurement_id"], "M-1")
        self.assertTrue(result["above_limit"])
        self.assertIsNone(result["alert"])
        self.assertEqual(self.post(payload), (HTTPStatus.OK, result))
        self.assertIsNone(self.post(json.dumps(measurement(2)))[1]["alert"])
        alert = self.post(json.dumps(measurement(3)))[1]["alert"]
        self.assertEqual(alert["measurement_id"], "M-3")

    def test_http_error_responses(self):
        for payload, media, path, status, code in (
            ("{", "application/json", "/measurements", 400, "invalid_measurement"),
            (" " * 4097, "application/json", "/measurements", 413, "body_too_large"),
            ("{}", "text/plain", "/measurements", 415, "unsupported_media_type"),
            ("{}", "application/json", "/other", 404, "unknown_endpoint"),
            (json.dumps(measurement(device="UNKNOWN")), "application/json", "/measurements", 404, "unknown_device"),
        ):
            with self.subTest(status=status, code=code):
                self.assertEqual(self.post(payload, media, path), (status, {"error": code}))
        self.assertEqual(self.post(json.dumps(measurement()))[0], 201)
        self.assertEqual(self.post(json.dumps(measurement(value=6))), (409, {"error": "measurement_conflict"}))
