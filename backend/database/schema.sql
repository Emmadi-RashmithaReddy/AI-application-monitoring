PRAGMA foreign_keys = ON;

-- 1. The applications we monitor
CREATE TABLE IF NOT EXISTS applications (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    name        TEXT NOT NULL UNIQUE,
    description TEXT,
    created_at  TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now'))
);

-- 2. Incidents (one row per problem found)
CREATE TABLE IF NOT EXISTS incidents (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    application_id   INTEGER NOT NULL REFERENCES applications(id),
    affected_service TEXT NOT NULL,
    severity         TEXT NOT NULL CHECK (severity IN ('Critical', 'High', 'Medium', 'Low')),
    status           TEXT NOT NULL DEFAULT 'Investigating'
                     CHECK (status IN ('Investigating', 'Identified', 'Resolved', 'Reopened')),
    probable_cause   TEXT,
    detected_at      TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
    resolved_at      TEXT,
    is_simulated     INTEGER NOT NULL DEFAULT 0
);

-- 3. Metrics (one row per measurement)
CREATE TABLE IF NOT EXISTS metrics (
    id                       INTEGER PRIMARY KEY AUTOINCREMENT,
    application_id           INTEGER NOT NULL REFERENCES applications(id),
    timestamp                TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
    cpu_percent              REAL,
    memory_percent           REAL,
    api_response_time_ms     REAL,
    request_count            INTEGER,
    error_count              INTEGER,
    error_rate               REAL,
    db_response_time_ms      REAL,
    db_connection_failures   INTEGER,
    is_available             INTEGER NOT NULL DEFAULT 1,
    data_source              TEXT NOT NULL DEFAULT 'system'
                             CHECK (data_source IN ('system', 'demo_app', 'simulated'))
);
CREATE INDEX IF NOT EXISTS idx_metrics_app_time ON metrics(application_id, timestamp);

-- 4. Logs
CREATE TABLE IF NOT EXISTS logs (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    application_id INTEGER REFERENCES applications(id),
    incident_id    INTEGER REFERENCES incidents(id),
    timestamp      TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
    service_name   TEXT NOT NULL,
    level          TEXT NOT NULL CHECK (level IN ('INFO', 'WARNING', 'ERROR')),
    message        TEXT NOT NULL,
    is_simulated   INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS idx_logs_time ON logs(timestamp);

-- 5. Root cause analysis results
CREATE TABLE IF NOT EXISTS root_cause_results (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    incident_id    INTEGER NOT NULL REFERENCES incidents(id),
    probable_cause TEXT NOT NULL,
    evidence_score REAL NOT NULL,
    evidence_json  TEXT,
    explanation    TEXT,
    created_at     TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now'))
);

-- 6. Troubleshooting recommendations
CREATE TABLE IF NOT EXISTS recommendations (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    incident_id INTEGER NOT NULL REFERENCES incidents(id),
    priority    INTEGER NOT NULL DEFAULT 1,
    action      TEXT NOT NULL,
    created_at  TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now'))
);

-- 7. Recovery checks
CREATE TABLE IF NOT EXISTS recovery_history (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    incident_id INTEGER NOT NULL REFERENCES incidents(id),
    checked_at  TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
    status      TEXT NOT NULL CHECK (status IN
                ('Recovery pending', 'Recovery verified', 'Recovery failed', 'Incident reopened')),
    notes       TEXT
);
-- 8. Anomaly predictions (one row per reading checked by the ML model)
CREATE TABLE IF NOT EXISTS anomaly_predictions (
    id                   INTEGER PRIMARY KEY AUTOINCREMENT,
    application_id       INTEGER REFERENCES applications(id),
    timestamp            TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
    cpu_percent          REAL,
    memory_percent       REAL,
    api_response_time_ms REAL,
    error_rate           REAL,
    anomaly_score        REAL NOT NULL,
    status               TEXT NOT NULL CHECK (status IN ('normal', 'anomaly')),
    data_source          TEXT NOT NULL DEFAULT 'simulated'
                         CHECK (data_source IN ('system', 'demo_app', 'simulated'))
);
-- 9. Incident timeline (the ordered events of one incident)
CREATE TABLE IF NOT EXISTS incident_timeline (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    incident_id INTEGER NOT NULL REFERENCES incidents(id),
    timestamp   TEXT NOT NULL,
    event_type  TEXT NOT NULL,
    description TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_timeline_incident ON incident_timeline(incident_id, timestamp);