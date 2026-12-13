"""Očakávania zmeny CH-01 pre špecifikáciu BS-01 v1.1."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from src.bs01 import MonitoringService, RequestError


LIMITS = {"CNC-ISEL": 4.5, "CNC-KONNECNY": 7.0}


def reading(number, value=5.0, device="CNC-ISEL", timestamp=None):
    return {
        "measurement_id": f"M-{number}",
        "measured_at": timestamp or f"2026-12-13T10:00:{number:02}Z",
        "device_id": device,
        "vibration_mm_s": value,
    }


class ChangeExperimentTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.database = Path(tmp.name) / "monitoring.sqlite3"
        self.service = MonitoringService(self.database, LIMITS)

    def test_alert_only_on_third_in_arrival_order(self):
        inputs = [
            reading(1), reading(2, timestamp="2026-12-13T09:00:00Z"),
            reading(3), reading(4),
        ]
        for data, expected_alert in zip(inputs, (False, False, True, False)):
            with self.subTest(measurement_id=data["measurement_id"]):
                status, result = self.service.evaluate(data)
                self.assertEqual(status, 201)
                self.assertTrue(result["above_limit"])
                self.assertEqual(result["alert"] is not None, expected_alert)
                if expected_alert:
                    self.assertEqual(result["alert"]["measurement_id"], data["measurement_id"])

    def test_at_or_below_limit_resets_series(self):
        values = (5, 5, 4.5, 5, 5, 5, 5, 4.0, 5, 5, 5)
        for number, value in enumerate(values, 1):
            with self.subTest(measurement=number, vibration=value):
                _, result = self.service.evaluate(reading(number, value))
                self.assertEqual(result["alert"] is not None, number in (6, 11))

    def test_series_isolated_and_ignores_rejected_or_replayed_requests(self):
        for number, value, device in (
            (1, 5, "CNC-ISEL"), (2, 8, "CNC-KONNECNY"),
            (3, 5, "CNC-ISEL"), (4, 8, "CNC-KONNECNY"),
        ):
            with self.subTest(measurement=number):
                _, result = self.service.evaluate(reading(number, value, device))
                self.assertIsNone(result["alert"])
        status, replayed = self.service.evaluate(reading(1))
        self.assertEqual(status, 200)
        for data, expected in (
            (reading(1, value=6), 409),
            (reading(5, value=-1), 400),
            (reading(5, device="UNKNOWN"), 404),
        ):
            with self.assertRaises(RequestError) as error:
                self.service.evaluate(data)
            self.assertEqual(error.exception.status, expected)
        self.assertIsNone(replayed["alert"])
        for number, value, device in ((5, 5, "CNC-ISEL"), (6, 8, "CNC-KONNECNY")):
            _, result = self.service.evaluate(reading(number, value, device))
            self.assertEqual(result["alert"]["device_id"], device)
            self.assertEqual(result["alert"]["measurement_id"], f"M-{number}")

    def test_series_survives_restart(self):
        for number in (1, 2):
            self.service.evaluate(reading(number))
        restarted = MonitoringService(self.database, LIMITS)
        status, result = restarted.evaluate(reading(3))
        self.assertEqual(status, 201)
        self.assertEqual(result["alert"]["measurement_id"], "M-3")
        self.assertEqual(restarted.evaluate(reading(3)), (200, result))
        self.assertIsNone(restarted.evaluate(reading(4))[1]["alert"])
