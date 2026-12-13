CREATE TABLE IF NOT EXISTS devices (
    id TEXT PRIMARY KEY, name TEXT NOT NULL, owner TEXT NOT NULL, sensor TEXT NOT NULL,
    vibration_limit REAL NOT NULL, physical_max REAL NOT NULL, interval_seconds INTEGER NOT NULL,
    last_seen TEXT, activated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS assessments (
    alert_id TEXT PRIMARY KEY, device_id TEXT NOT NULL REFERENCES devices(id),
    verdict TEXT NOT NULL, notes TEXT NOT NULL, assessed_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS work_orders (
    id INTEGER PRIMARY KEY, device_id TEXT NOT NULL REFERENCES devices(id),
    alert_id TEXT REFERENCES assessments(alert_id), state TEXT NOT NULL, created_at TEXT NOT NULL,
    activity TEXT NOT NULL, findings TEXT NOT NULL, urgency TEXT NOT NULL, planned_minutes INTEGER NOT NULL,
    shutdown INTEGER NOT NULL, supplies TEXT NOT NULL,
    scheduled_for TEXT, assignee TEXT, decision TEXT, decided_at TEXT,
    performed TEXT, cause TEXT, parts TEXT, downtime INTEGER, failed INTEGER, performed_at TEXT,
    returned_to_service INTEGER, closed_at TEXT
);
CREATE TABLE IF NOT EXISTS monitoring_incidents (
    id INTEGER PRIMARY KEY, device_id TEXT NOT NULL REFERENCES devices(id),
    kind TEXT NOT NULL, state TEXT NOT NULL, started_at TEXT NOT NULL, detected_at TEXT NOT NULL,
    inspection TEXT, report TEXT, diagnosis TEXT, repair_plan TEXT, shutdown INTEGER,
    approved_at TEXT, verification TEXT, restored_at TEXT
);
CREATE UNIQUE INDEX IF NOT EXISTS one_open_incident ON monitoring_incidents(device_id) WHERE restored_at IS NULL;
CREATE TABLE IF NOT EXISTS reviews (
    id INTEGER PRIMARY KEY, device_id TEXT REFERENCES devices(id), date_from TEXT NOT NULL, date_to TEXT NOT NULL,
    operating_hours REAL NOT NULL, notes TEXT NOT NULL, recommendation TEXT NOT NULL, metrics TEXT NOT NULL,
    state TEXT NOT NULL, created_at TEXT NOT NULL, approved_at TEXT
);
CREATE TABLE IF NOT EXISTS proposals (
    id INTEGER PRIMARY KEY, device_id TEXT NOT NULL, name TEXT NOT NULL, owner TEXT NOT NULL,
    reason TEXT NOT NULL, review_id INTEGER REFERENCES reviews(id), state TEXT NOT NULL, created_at TEXT NOT NULL,
    sensor TEXT, installation TEXT, vibration_limit REAL, physical_max REAL, interval_seconds INTEGER,
    scheduled_for TEXT, decision TEXT, trial_reading REAL, trial_above INTEGER, training TEXT, activated_at TEXT
);
CREATE UNIQUE INDEX IF NOT EXISTS one_open_proposal ON proposals(device_id)
WHERE state NOT IN ('active', 'declined');
CREATE TABLE IF NOT EXISTS configuration_log (
    id INTEGER PRIMARY KEY, proposal_id INTEGER NOT NULL REFERENCES proposals(id),
    device_id TEXT NOT NULL REFERENCES devices(id), author TEXT NOT NULL,
    changed_at TEXT NOT NULL, reason TEXT NOT NULL, previous TEXT, configuration TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS workflow_log (
    id INTEGER PRIMARY KEY, area TEXT NOT NULL, record_id TEXT NOT NULL, action TEXT NOT NULL,
    actor TEXT NOT NULL, occurred_at TEXT NOT NULL, details TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS pilot_metadata (key TEXT PRIMARY KEY);
