CREATE TABLE step_submissions (
    step_id TEXT NOT NULL REFERENCES steps(id),
    unit_version INTEGER NOT NULL,
    source TEXT NOT NULL,
    passed_at TEXT NOT NULL,
    PRIMARY KEY (step_id, unit_version)
);
