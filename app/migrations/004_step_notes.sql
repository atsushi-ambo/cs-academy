CREATE TABLE step_notes (
    step_id TEXT NOT NULL REFERENCES steps(id),
    unit_version INTEGER NOT NULL,
    day TEXT NOT NULL,
    body TEXT NOT NULL,
    PRIMARY KEY (step_id, unit_version)
);
