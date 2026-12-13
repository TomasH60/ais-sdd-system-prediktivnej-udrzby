"""Lokálny pilot HJ-Mechanical, špecifikácia v2.0."""

from contextlib import closing, contextmanager
from datetime import date, datetime, timedelta, timezone
import json
from pathlib import Path
import sqlite3

from .bs01 import IDENTIFIER, MonitoringService, RequestError, is_vibration


ROLES = {"operator", "manager", "technician"}
DEVICE_NAMES = {"CNC-ISEL": "CNC fréza Isel", "CNC-KONNECNY": "CNC fréza Konnečný"}


def utc_now():
    return datetime.now(timezone.utc)


def timestamp(value):
    return value.strftime("%Y-%m-%dT%H:%M:%SZ")


def field(data, key, *, optional=False, maximum=1000):
    value = data.get(key, "")
    if not isinstance(value, str) or len(value.strip()) > maximum or (not optional and not value.strip()):
        raise RequestError(400, f"invalid_{key}")
    return value.strip()


def identifier(data):
    value = field(data, "device_id")
    if not IDENTIFIER.fullmatch(value):
        raise RequestError(400, "invalid_device_id")
    return value


def number(data, key, *, minimum=0, maximum=1000000, integer=False):
    value = data.get(key)
    if not is_vibration(value) or not minimum <= value <= maximum or (integer and type(value) is not int):
        raise RequestError(400, f"invalid_{key}")
    return value


def flag(data, key):
    value = data.get(key)
    if type(value) is not bool:
        raise RequestError(400, f"invalid_{key}")
    return int(value)


def option(data, key, choices):
    value = field(data, key)
    if value not in choices:
        raise RequestError(400, f"invalid_{key}")
    return value


def day(data, key):
    value = field(data, key)
    try:
        if date.fromisoformat(value).isoformat() == value:
            return value
    except ValueError:
        pass
    raise RequestError(400, f"invalid_{key}")


def insert(db, table, values):
    columns = ", ".join(values)
    placeholders = ", ".join("?" for _ in values)
    return db.execute(f"INSERT INTO {table} ({columns}) VALUES ({placeholders})", tuple(values.values())).lastrowid


def update(db, table, record_id, values):
    assignments = ", ".join(f"{key} = ?" for key in values)
    db.execute(f"UPDATE {table} SET {assignments} WHERE id = ?", (*values.values(), record_id))


class Pilot(MonitoringService):
    def __init__(self, database, limits, *, clock=utc_now, seed=False):
        super().__init__(database, limits)
        self.clock = clock
        with closing(sqlite3.connect(self.database)) as db:
            db.executescript(Path(__file__).with_name("pilot.sql").read_text(encoding="utf-8"))
        with self.transaction() as db:
            for device, limit in limits.items():
                db.execute("""
                    INSERT OR IGNORE INTO devices VALUES (?, ?, ?, ?, ?, ?, ?, NULL, ?)
                """, (device, DEVICE_NAMES.get(device, device), "Výrobný pracovník", "Snímač vibrácií",
                      limit, max(50, 2 * limit), 3600, timestamp(clock())))
            if seed and not db.execute("SELECT 1 FROM pilot_metadata WHERE key = 'sample'").fetchone():
                if not db.execute("SELECT 1 FROM measurements LIMIT 1").fetchone():
                    self.seed_measurements(db)
                db.execute("INSERT INTO pilot_metadata VALUES ('sample')")

    @contextmanager
    def transaction(self, *, write=True):
        with closing(sqlite3.connect(self.database)) as db, db:
            db.row_factory = sqlite3.Row
            db.execute("PRAGMA foreign_keys = ON")
            db.execute("BEGIN IMMEDIATE" if write else "BEGIN")
            yield db

    def seed_measurements(self, db):
        for device in db.execute("SELECT id, vibration_limit FROM devices").fetchall():
            peak = device["vibration_limit"]
            for i, factor in enumerate((.33, .45, .4, .58, .48, .54, .69, .62, .68, 1.12, 1.24, 1.38)):
                value = round(peak * factor, 2)
                data = {"measurement_id": f"sample-{device['id'][:50]}-{i}", "device_id": device["id"],
                        "measured_at": timestamp(self.clock() - timedelta(minutes=(11 - i) * 4))}
                self.process_new(db, data, value)

    def device(self, db, device_id):
        row = db.execute("SELECT * FROM devices WHERE id = ?", (device_id,)).fetchone()
        if row is None:
            raise RequestError(404, "unknown_device")
        return row

    def limit_for(self, connection, device_id):
        return self.device(connection, device_id)["vibration_limit"]

    def process_new(self, connection, data, value):
        device = self.device(connection, data["device_id"])
        now = timestamp(self.clock())
        if value > device["physical_max"]:
            self.open_incident(connection, device["id"], "implausible", now, now)
            return 422, {"error": "implausible_measurement"}
        status, result = super().process_new(connection, data, value)
        connection.execute("UPDATE devices SET last_seen = ? WHERE id = ?", (now, device["id"]))
        connection.execute("""
            UPDATE monitoring_incidents SET restored_at = ?, state = 'restored'
            WHERE device_id = ? AND state = 'verifying'
        """, (now, device["id"]))
        return status, result

    @staticmethod
    def open_incident(db, device, kind, started, detected):
        db.execute("""
            INSERT OR IGNORE INTO monitoring_incidents(device_id, kind, state, started_at, detected_at)
            VALUES (?, ?, 'open', ?, ?)
        """, (device, kind, started, detected))

    def check_monitoring(self):
        with self.transaction() as db:
            now = self.clock()
            for device in db.execute("SELECT * FROM devices"):
                anchor = device["last_seen"] or device["activated_at"]
                due = datetime.fromisoformat(anchor) + timedelta(seconds=device["interval_seconds"])
                if now > due:
                    self.open_incident(db, device["id"], "timeout", timestamp(due), timestamp(now))

    @staticmethod
    def record(db, table, data, states):
        key = number(data, "id", minimum=1, maximum=2**53-1, integer=True)
        record = db.execute(f"SELECT * FROM {table} WHERE id = ?", (key,)).fetchone()
        if record is None:
            raise RequestError(404, "unknown_record")
        if record["state"] not in states:
            raise RequestError(409, "invalid_transition")
        return record

    def alerts(self, db, device_id=None, start=None, end=None):
        clauses = ["json_type(m.response, '$.alert') = 'object'"]
        params = []
        if device_id:
            clauses.append("m.device_id = ?")
            params.append(device_id)
        if start:
            clauses.append("substr(m.measured_at, 1, 10) >= ?")
            params.append(start)
        if end:
            clauses.append("substr(m.measured_at, 1, 10) <= ?")
            params.append(end)
        sql = f"""
            SELECT m.response, a.verdict, a.notes, a.assessed_at FROM measurements m
            LEFT JOIN assessments a ON a.alert_id = json_extract(m.response, '$.alert.alert_id')
            WHERE {' AND '.join(clauses)} ORDER BY m.sequence DESC
        """
        return [json.loads(row[0])["alert"] | dict(verdict=row[1], notes=row[2], assessed_at=row[3])
                for row in db.execute(sql, params)]

    def metrics(self, db, device, start, end, hours):
        alerts = self.alerts(db, device, start, end)
        orders = list(db.execute("""
            SELECT * FROM work_orders
            WHERE state = 'closed' AND substr(performed_at, 1, 10) BETWEEN ? AND ?
                  AND (? IS NULL OR device_id = ?)
        """, (start, end, device, device)))
        assessed = [a for a in alerts if a["verdict"]]
        confirmed = sum(a["verdict"] == "confirmed" for a in assessed)
        downtime = sum(o["downtime"] for o in orders if o["urgency"] == "urgent")
        reaction = [(datetime.fromisoformat(a["assessed_at"]) - datetime.fromisoformat(a["measured_at"])).total_seconds() / 60
                    for a in assessed if a["assessed_at"] >= a["measured_at"]]
        causes = [(o["device_id"], o["cause"].casefold()) for o in orders if o["failed"]]
        return {
            "alerts": len(alerts), "assessed": len(assessed), "confirmed": confirmed,
            "confirmed_percent": round(100 * confirmed / len(assessed), 1) if assessed else None,
            "completed": len(orders), "unwarned_failures": sum(o["failed"] and not o["alert_id"] for o in orders),
            "unplanned_minutes": downtime, "unplanned_minutes_per_100h": round(downtime * 100 / hours, 1) if hours else None,
            "average_reaction_minutes": round(sum(reaction) / len(reaction), 1) if reaction else None,
            "repeated_failures": len(causes) - len(set(causes)),
        }

    def view(self, query):
        device = query.get("device_id", [None])[0] or None
        current = self.clock().date()
        start = day({"start": query.get("from", [(current - timedelta(days=30)).isoformat()])[0]}, "start")
        end = day({"end": query.get("to", [current.isoformat()])[0]}, "end")
        if start > end:
            raise RequestError(400, "invalid_period")
        with self.transaction(write=False) as db:
            if device:
                self.device(db, device)
            def rows(sql, params=()):
                return [dict(row) for row in db.execute(sql, params)]
            return {
                "devices": rows("SELECT * FROM devices ORDER BY name"),
                "measurements": rows("""
                    SELECT measurement_id, device_id, measured_at, vibration_mm_s, above_limit
                    FROM measurements WHERE (? IS NULL OR device_id = ?)
                    AND substr(measured_at, 1, 10) BETWEEN ? AND ? ORDER BY sequence DESC LIMIT 300
                """, (device, device, start, end)),
                "alerts": self.alerts(db),
                "period_alerts": self.alerts(db, device, start, end),
                "period_orders": rows("""
                    SELECT * FROM work_orders WHERE (? IS NULL OR device_id = ?)
                    AND substr(COALESCE(performed_at, created_at), 1, 10) BETWEEN ? AND ? ORDER BY id DESC
                """, (device, device, start, end)),
                "orders": rows("SELECT * FROM work_orders ORDER BY id DESC"),
                "incidents": rows("SELECT * FROM monitoring_incidents ORDER BY id DESC"),
                "reviews": rows("SELECT * FROM reviews ORDER BY id DESC"),
                "proposals": rows("SELECT * FROM proposals ORDER BY id DESC"),
                "configuration_log": rows("SELECT * FROM configuration_log ORDER BY id DESC"),
                "workflow_log": rows("SELECT * FROM workflow_log ORDER BY id DESC LIMIT 30"),
                "metrics": self.metrics(db, device, start, end, 0), "period": {"from": start, "to": end},
            }

    def action(self, action, actor, data):
        if not isinstance(data, dict):
            raise RequestError(400, "invalid_body")
        entry = ACTIONS.get(action)
        if entry is None:
            raise RequestError(404, "unknown_endpoint")
        role, area, handler = entry
        if actor != role:
            raise RequestError(403, "forbidden")
        now = timestamp(self.clock())
        with self.transaction() as db:
            record_id = handler(self, db, action, data, now)
            insert(db, "workflow_log", {"area": area, "record_id": str(record_id), "action": action,
                                       "actor": actor, "occurred_at": now, "details": json.dumps(data)})
        return {"id": record_id}

    def assess(self, db, action, data, now):
        alert_id = field(data, "alert_id")
        row = db.execute("SELECT response FROM measurements WHERE measurement_id = ?",
                         (alert_id.removeprefix("alert-"),)).fetchone()
        alert = json.loads(row[0])["alert"] if row else None
        if not alert or alert["alert_id"] != alert_id:
            raise RequestError(404, "unknown_alert")
        if db.execute("SELECT 1 FROM assessments WHERE alert_id = ?", (alert_id,)).fetchone():
            raise RequestError(409, "already_assessed")
        insert(db, "assessments", {"alert_id": alert_id, "device_id": alert["device_id"],
                                   "verdict": option(data, "verdict", {"confirmed", "dismissed"}),
                                   "notes": field(data, "notes"), "assessed_at": now})
        return alert_id

    def order_create(self, db, action, data, now):
        device = self.device(db, identifier(data))
        alert_id = field(data, "alert_id", optional=True)
        if alert_id:
            alert = db.execute("SELECT * FROM assessments WHERE alert_id = ?", (alert_id,)).fetchone()
            if not alert or alert["device_id"] != device["id"] or alert["verdict"] != "confirmed":
                raise RequestError(409, "unconfirmed_alert")
        return insert(db, "work_orders", {
            "device_id": device["id"], "alert_id": alert_id or None, "state": "submitted", "created_at": now,
            "activity": field(data, "activity"), "findings": field(data, "findings"),
            "urgency": option(data, "urgency", {"planned", "urgent"}),
            "planned_minutes": number(data, "planned_minutes", minimum=1, integer=True),
            "shutdown": flag(data, "shutdown"), "supplies": field(data, "supplies", optional=True),
        })

    def order_progress(self, db, action, data, now):
        states = {
            "order_approve": ("submitted",), "order_decline": ("submitted",),
            "order_resubmit": ("deferred", "approved"), "order_start": ("approved",),
            "order_complete": ("in_progress",), "order_close": ("performed",),
            "order_reopen": ("performed",),
        }
        row = self.record(db, "work_orders", data, states[action])
        if action == "order_approve":
            changes = {"state": "approved", "assignee": field(data, "assignee"),
                       "scheduled_for": day(data, "scheduled_for"), "decision": field(data, "decision", optional=True),
                       "decided_at": now}
        elif action == "order_decline":
            changes = {"state": option(data, "outcome", {"declined", "deferred"}),
                       "decision": field(data, "decision"), "decided_at": now}
        elif action == "order_resubmit":
            changes = {"state": "submitted", "activity": field(data, "activity"),
                       "urgency": option(data, "urgency", {"planned", "urgent"}),
                       "scheduled_for": day(data, "scheduled_for"), "decided_at": None,
                       "assignee": None}
        elif action == "order_start":
            changes = {"state": "in_progress"}
        elif action == "order_complete":
            changes = {"state": "performed", "performed": field(data, "performed"),
                       "cause": field(data, "cause"), "parts": field(data, "parts", optional=True),
                       "downtime": number(data, "downtime", integer=True), "failed": flag(data, "failed"),
                       "performed_at": now}
        elif action == "order_reopen":
            changes = {"state": "in_progress", "decision": field(data, "decision")}
        else:
            changes = {"state": "closed", "returned_to_service": flag(data, "returned_to_service"),
                       "decision": field(data, "decision"), "closed_at": now}
        update(db, "work_orders", row["id"], changes)
        return row["id"]

    def review_create(self, db, action, data, now):
        device = identifier(data) if data.get("device_id") else None
        if device:
            self.device(db, device)
        start, end = day(data, "date_from"), day(data, "date_to")
        if start > end:
            raise RequestError(400, "invalid_period")
        hours = number(data, "operating_hours")
        return insert(db, "reviews", {"device_id": device, "date_from": start, "date_to": end,
                                     "operating_hours": hours, "notes": field(data, "notes"),
                                     "recommendation": field(data, "recommendation"),
                                     "metrics": json.dumps(self.metrics(db, device, start, end, hours)),
                                     "state": "proposed", "created_at": now})

    def review_approve(self, db, action, data, now):
        review = self.record(db, "reviews", data, ("proposed",))
        update(db, "reviews", review["id"], {"state": "approved", "approved_at": now})
        return review["id"]

    def incident_progress(self, db, action, data, now):
        steps = {
            "incident_inspect": ("open", "inspected", "inspection"),
            "incident_report": ("inspected", "reported", "report"),
            "incident_diagnose": ("reported", "diagnosed", "diagnosis"),
            "incident_plan": ("diagnosed", "planned", "repair_plan"),
            "incident_approve": ("planned", "approved", None),
        }
        if action == "incident_verify":
            row = self.record(db, "monitoring_incidents", data, ("planned", "approved"))
            if row["shutdown"] and row["state"] != "approved":
                raise RequestError(409, "approval_required")
            changes = {"state": "verifying", "verification": field(data, "verification")}
        else:
            before, after, key = steps[action]
            row = self.record(db, "monitoring_incidents", data, (before,))
            changes = {"state": after}
            if key:
                changes[key] = field(data, key)
            if action == "incident_plan":
                changes["shutdown"] = flag(data, "shutdown")
            if action == "incident_approve":
                changes["approved_at"] = now
        update(db, "monitoring_incidents", row["id"], changes)
        return row["id"]

    def proposal_create(self, db, action, data, now):
        device = identifier(data)
        review = None
        if data.get("review_id") is not None:
            review = self.record(db, "reviews", {"id": data["review_id"]}, ("approved",))
            if review["device_id"] and review["device_id"] != device:
                raise RequestError(409, "review_device_mismatch")
        if db.execute("""
            SELECT 1 FROM proposals WHERE device_id = ? AND state NOT IN ('active', 'declined')
        """, (device,)).fetchone():
            raise RequestError(409, "proposal_in_progress")
        return insert(db, "proposals", {
            "device_id": device, "name": field(data, "name"), "owner": field(data, "owner"),
            "reason": field(data, "reason"), "state": "requested", "created_at": now,
            "review_id": review["id"] if review else None,
        })

    def proposal_progress(self, db, action, data, now):
        states = {
            "proposal_design": ("requested",), "proposal_approve": ("designed",),
            "proposal_decline": ("requested", "designed"), "proposal_install": ("approved",),
            "proposal_sample": ("trial",), "proposal_train": ("verified",), "proposal_activate": ("trained",),
        }
        row = self.record(db, "proposals", data, states[action])
        if action == "proposal_design":
            limit = number(data, "vibration_limit", minimum=.01)
            maximum = number(data, "physical_max", minimum=.01)
            if maximum <= limit:
                raise RequestError(400, "invalid_physical_max")
            changes = {"state": "designed", "sensor": field(data, "sensor"),
                       "installation": field(data, "installation"), "vibration_limit": limit,
                       "physical_max": maximum,
                       "interval_seconds": number(data, "interval_seconds", minimum=30, maximum=28800, integer=True)}
        elif action == "proposal_approve":
            changes = {"state": "approved", "scheduled_for": day(data, "scheduled_for")}
        elif action == "proposal_decline":
            changes = {"state": "declined", "decision": field(data, "decision")}
        elif action == "proposal_install":
            changes = {"state": "trial"}
        elif action == "proposal_sample":
            value = number(data, "trial_reading", maximum=row["physical_max"])
            changes = {"state": "verified", "trial_reading": value, "trial_above": int(value > row["vibration_limit"])}
        elif action == "proposal_train":
            changes = {"state": "trained", "training": field(data, "training")}
        else:
            previous = db.execute("SELECT * FROM devices WHERE id = ?", (row["device_id"],)).fetchone()
            keys = ("name", "owner", "sensor", "vibration_limit", "physical_max", "interval_seconds")
            configuration = {key: row[key] for key in keys}
            db.execute("""
                INSERT INTO devices (id, name, owner, sensor, vibration_limit, physical_max, interval_seconds, activated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(id) DO UPDATE SET name = excluded.name, owner = excluded.owner, sensor = excluded.sensor,
                    vibration_limit = excluded.vibration_limit, physical_max = excluded.physical_max,
                    interval_seconds = excluded.interval_seconds
            """, (row["device_id"], *configuration.values(), now))
            insert(db, "configuration_log", {"proposal_id": row["id"], "device_id": row["device_id"],
                                            "author": "manager", "changed_at": now, "reason": row["reason"],
                                            "previous": json.dumps({key: previous[key] for key in keys}) if previous else None,
                                            "configuration": json.dumps(configuration)})
            changes = {"state": "active", "activated_at": now}
        update(db, "proposals", row["id"], changes)
        return row["id"]


ACTIONS = {
    "assess": ("operator", "BS-01", Pilot.assess),
    "order_create": ("operator", "BS-02", Pilot.order_create),
    **{f"order_{suffix}": (role, "BS-02", Pilot.order_progress) for suffix, role in (
        ("approve", "manager"), ("decline", "manager"), ("resubmit", "operator"), ("start", "operator"),
        ("complete", "operator"), ("close", "manager"), ("reopen", "manager"),
    )},
    "review_create": ("technician", "BS-03", Pilot.review_create),
    "review_approve": ("manager", "BS-03", Pilot.review_approve),
    **{f"incident_{suffix}": (role, "BS-04", Pilot.incident_progress) for suffix, role in (
        ("inspect", "operator"), ("report", "operator"), ("diagnose", "technician"),
        ("plan", "technician"), ("approve", "manager"), ("verify", "technician"),
    )},
    "proposal_create": ("manager", "BS-05", Pilot.proposal_create),
    **{f"proposal_{suffix}": (role, "BS-05", Pilot.proposal_progress) for suffix, role in (
        ("design", "technician"), ("approve", "manager"), ("decline", "manager"),
        ("install", "technician"), ("sample", "operator"), ("train", "technician"), ("activate", "manager"),
    )},
}
