"""Akceptačné testy lokálneho pilotu v2.0."""

from contextlib import closing
from datetime import datetime, timedelta, timezone
from http.client import HTTPConnection
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
import unittest

from src.app import PilotServer
from src.bs01 import RequestError
from src.pilot import Pilot, timestamp


class PilotTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.database = Path(directory.name) / "pilot.sqlite3"
        self.now = datetime(2026, 12, 13, 10, tzinfo=timezone.utc)
        self.config = {"CNC-ISEL": 4.5, "CNC-KONECNY": 7.0}
        self.pilot = Pilot(self.database, self.config, clock=lambda: self.now)
        self.next_id = 1

    def measurement(self, value, device="CNC-ISEL"):
        reading = {"device_id": device, "vibration_mm_s": value,
                   "measurement_id": f"M-{self.next_id}", "measured_at": timestamp(self.now)}
        self.next_id += 1
        return self.pilot.evaluate(reading)

    def act(self, action, actor, **fields):
        return self.pilot.action(action, actor, fields)["id"]

    def confirm_alert(self):
        self.measurement(5)
        self.measurement(5)
        _, response = self.measurement(5)
        alert_id = response["alert"]["alert_id"]
        self.act("assess", "operator", alert_id=alert_id, verdict="confirmed", notes="Vôľa ložiska.")
        return alert_id

    def create_order(self, alert_id=""):
        return self.act("order_create", "operator", device_id="CNC-ISEL", alert_id=alert_id,
                        activity="Skontrolovať ložisko", findings="Vibrácie vretena", urgency="urgent",
                        planned_minutes=70, shutdown=True, supplies="Ložisko")

    def complete_order(self, order_id):
        self.act("order_approve", "manager", id=order_id, scheduled_for="2026-12-13",
                 assignee="Interný servis", decision="Po skončení výroby")
        self.act("order_start", "operator", id=order_id)
        self.act("order_complete", "operator", id=order_id, performed="Výmena ložiska",
                 cause="Opotrebenie", parts="Ložisko", downtime=60, failed=True)
        self.act("order_close", "manager", id=order_id, returned_to_service=True, decision="Overené")

    def test_assessment_is_traceable_and_read_only_after_recording(self):
        alert_id = self.confirm_alert()
        alert = self.pilot.view({})["alerts"][0]
        self.assertEqual((alert["alert_id"], alert["measurement_id"], alert["verdict"]), (alert_id, "M-3", "confirmed"))
        with self.assertRaises(RequestError) as error:
            self.act("assess", "operator", alert_id=alert_id, verdict="dismissed", notes="Zmena")
        self.assertEqual(error.exception.status, 409)

    def test_confirmed_alert_flows_into_closed_order(self):
        alert = self.confirm_alert()
        order_id = self.create_order(alert)
        self.complete_order(order_id)
        order = self.pilot.view({})["orders"][0]
        self.assertEqual((order["alert_id"], order["state"], order["downtime"], order["returned_to_service"]),
                         (alert, "closed", 60, 1))

    def test_order_role_and_transition_checks(self):
        order_id = self.create_order()
        with self.assertRaises(RequestError) as error:
            self.act("order_approve", "operator", id=order_id)
        self.assertEqual(error.exception.status, 403)
        with self.assertRaises(RequestError) as error:
            self.act("order_start", "operator", id=order_id)
        self.assertEqual(error.exception.status, 409)
        self.act("order_decline", "manager", id=order_id, outcome="deferred", decision="Čakáme na diel")
        self.act("order_resubmit", "operator", id=order_id, scheduled_for="2026-12-14",
                 activity="Výmena pri dostupnom diele", urgency="planned")
        self.assertEqual(self.pilot.view({})["orders"][0]["state"], "submitted")

    def test_period_filter_and_saved_review_metrics(self):
        alert = self.confirm_alert()
        self.complete_order(self.create_order(alert))
        self.complete_order(self.create_order())
        with self.assertRaises(RequestError) as error:
            self.act("review_create", "technician", device_id="CNC-ISEL", date_from="2026-12-13",
                     date_to="2026-12-13", operating_hours=200, notes="Rola mimo BS-03.", recommendation="Žiadna.")
        self.assertEqual(error.exception.status, 403)
        review = self.act("review_create", "manager", device_id="CNC-ISEL", date_from="2026-12-13",
                          date_to="2026-12-13", operating_hours=200, notes="Dve urgentné opravy.",
                          recommendation="Overiť nastavenie limitu.")
        self.act("review_approve", "manager", id=review)
        result = self.pilot.view({"device_id": ["CNC-ISEL"]})["reviews"][0]
        self.assertEqual((result["id"], result["state"]), (review, "approved"))
        snapshot = json.loads(result["metrics"])
        self.assertEqual((snapshot["confirmed_percent"], snapshot["unwarned_failures"],
                          snapshot["unplanned_minutes_per_100h"], snapshot["repeated_failures"]), (100, 1, 60, 1))
        filtered = self.pilot.view({"device_id": ["CNC-KONECNY"], "from": ["2026-12-12"], "to": ["2026-12-12"]})
        self.assertEqual((filtered["measurements"], filtered["period_alerts"], filtered["metrics"]["completed"]), ([], [], 0))

    def test_timeout_creates_single_incident_and_restores_after_verified_reading(self):
        self.measurement(3)
        self.now += timedelta(hours=1, seconds=5)
        self.pilot.check_monitoring()
        self.pilot.check_monitoring()
        incidents = self.pilot.view({})["incidents"]
        applicable = [item for item in incidents if item["device_id"] == "CNC-ISEL"]
        self.assertEqual(len(applicable), 1)
        incident = applicable[0]
        self.assertEqual((incident["kind"], incident["started_at"]), ("timeout", "2026-12-13T11:00:00Z"))
        incident_id = incident["id"]
        self.act("incident_inspect", "operator", id=incident_id, inspection="Snímač nemá napájanie")
        self.act("incident_report", "operator", id=incident_id, report="Dáta z linky chýbajú")
        self.act("incident_diagnose", "technician", id=incident_id, diagnosis="Chybná kabeláž")
        self.act("incident_plan", "technician", id=incident_id, repair_plan="Výmena kábla", shutdown=True)
        with self.assertRaises(RequestError) as error:
            self.act("incident_verify", "technician", id=incident_id, verification="Vymenené")
        self.assertEqual(error.exception.code, "approval_required")
        self.act("incident_approve", "manager", id=incident_id)
        self.act("incident_verify", "technician", id=incident_id, verification="Kabeláž a prenos overené")
        self.assertEqual(self.measurement(3)[0], 201)
        restored = next(item for item in self.pilot.view({})["incidents"] if item["id"] == incident_id)
        self.assertEqual((restored["state"], restored["restored_at"]), ("restored", timestamp(self.now)))

    def test_implausible_value_is_excluded_from_warning_and_history(self):
        status, response = self.measurement(51)
        self.assertEqual((status, response["error"]), (422, "implausible_measurement"))
        state = self.pilot.view({})
        self.assertEqual(state["incidents"][0]["kind"], "implausible")
        self.assertFalse(state["measurements"])
        self.assertFalse(state["alerts"])

    def test_approved_configuration_changes_live_limits_and_audit(self):
        review = self.act("review_create", "manager", device_id="CNC-ISEL", date_from="2026-12-13",
                          date_to="2026-12-13", operating_hours=0, notes="Overenie limitu",
                          recommendation="Upraviť limit na 6")
        self.act("review_approve", "manager", id=review)
        proposal = self.act("proposal_create", "manager", device_id="CNC-ISEL",
                            name="Isel", owner="CNC frézar", reason="Overená kalibrácia", review_id=review)
        self.act("proposal_design", "technician", id=proposal, sensor="VVB001", installation="Bez montáže",
                 vibration_limit=6, physical_max=55, interval_seconds=600)
        self.act("proposal_approve", "manager", id=proposal, scheduled_for="2026-12-13")
        self.act("proposal_install", "technician", id=proposal)
        with self.assertRaises(RequestError):
            self.act("proposal_sample", "operator", id=proposal, trial_reading=56)
        self.act("proposal_sample", "operator", id=proposal, trial_reading=5)
        self.act("proposal_train", "technician", id=proposal, training="Zaškolený CNC frézar.")
        self.assertTrue(self.measurement(5)[1]["above_limit"])
        self.act("proposal_activate", "manager", id=proposal)
        self.pilot = Pilot(self.database, self.config, clock=lambda: self.now)
        self.assertFalse(self.measurement(5)[1]["above_limit"])
        state = self.pilot.view({})
        self.assertEqual(state["proposals"][0]["review_id"], review)
        log = state["configuration_log"][0]
        self.assertEqual((log["author"], log["reason"], json.loads(log["previous"])["vibration_limit"],
                          json.loads(log["configuration"])["vibration_limit"]), ("manager", "Overená kalibrácia", 4.5, 6))

    def test_new_machine_accepts_readings_after_activation(self):
        proposal = self.act("proposal_create", "manager", device_id="LIS-01",
                            name="Lis 01", owner="Obsluha lisu", reason="Rozšírenie pilotu")
        with self.assertRaises(RequestError) as error:
            self.measurement(2, "LIS-01")
        self.assertEqual(error.exception.code, "unknown_device")
        self.act("proposal_design", "technician", id=proposal, sensor="VVB001", installation="Na ložisku",
                 vibration_limit=6, physical_max=55, interval_seconds=600)
        self.act("proposal_approve", "manager", id=proposal, scheduled_for="2026-12-13")
        self.act("proposal_install", "technician", id=proposal)
        self.act("proposal_sample", "operator", id=proposal, trial_reading=3)
        self.act("proposal_train", "technician", id=proposal, training="Zaškolená obsluha lisu.")
        self.act("proposal_activate", "manager", id=proposal)
        self.assertEqual(self.measurement(2, "LIS-01")[0], 201)

    def test_http_serves_interface_and_guards_actor(self):
        server = PilotServer(self.pilot, 0)
        self.addCleanup(server.server_close)
        worker = Thread(target=server.serve_forever, kwargs={"poll_interval": .01})
        worker.start()
        self.addCleanup(worker.join)
        self.addCleanup(server.shutdown)
        with closing(HTTPConnection("127.0.0.1", server.server_port, timeout=5)) as client:
            for path, media, expected in (("/", "text/html", b"BS-05"), ("/style.css", "text/css", b".sidebar"),
                                           ("/app.js", "text/javascript", b"renderIncidents"),
                                           ("/api/state", "application/json", b'"devices"')):
                client.request("GET", path)
                response = client.getresponse()
                self.assertEqual(response.status, 200)
                self.assertTrue(response.getheader("Content-Type").startswith(media))
                self.assertIn(expected, response.read())
            client.request("POST", "/api/actions/order_create", "{}",
                           {"Content-Type": "application/json", "X-Demo-Role": "manager"})
            response = client.getresponse()
            self.assertEqual((response.status, json.loads(response.read())), (403, {"error": "forbidden"}))
