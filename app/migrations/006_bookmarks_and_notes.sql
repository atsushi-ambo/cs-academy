CREATE TABLE unit_bookmarks (
    unit_id TEXT PRIMARY KEY REFERENCES units(id),
    created_at TEXT NOT NULL
);

CREATE TABLE unit_notes (
    unit_id TEXT PRIMARY KEY REFERENCES units(id),
    body TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
