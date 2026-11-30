# Optional home lab: PostgreSQL table links

Use a PostgreSQL database set aside for practice. Start psql with psql -X -qAt name_of_practice_database.
The flags skip startup settings and print query rows without headings. Paste this SQL into psql.

```sql
BEGIN;
CREATE TEMP TABLE sites (id text PRIMARY KEY);
CREATE TEMP TABLE servers (
    id text PRIMARY KEY,
    site_id text NOT NULL REFERENCES sites(id)
);
CREATE TEMP TABLE cards (
    server_id text PRIMARY KEY REFERENCES servers(id),
    label text NOT NULL
);
CREATE TEMP TABLE checks (id text PRIMARY KEY);
CREATE TEMP TABLE links (
    server_id text REFERENCES servers(id),
    check_id text REFERENCES checks(id),
    PRIMARY KEY (server_id, check_id)
);
INSERT INTO sites VALUES ('east');
INSERT INTO servers VALUES ('web', 'east'), ('db', 'east');
INSERT INTO cards VALUES ('db', 'primary');
INSERT INTO checks VALUES ('disk'), ('cpu');
INSERT INTO links VALUES ('web', 'disk'), ('web', 'cpu'), ('db', 'disk');
SELECT server_id FROM links WHERE check_id = 'disk' ORDER BY server_id;
```

In SQL, PRIMARY KEY means unique and not empty. REFERENCES other(id) is a foreign key: the value must exist in that table.
PRIMARY KEY (server_id, check_id) makes the pair unique. A TEMP table lives only in this session.

Expect db on one line and web on the next. Both servers also share one site. Only db has a card.
Try to repeat a whole link. A savepoint is a place you can return to inside a transaction.

```sql
SAVEPOINT before_duplicate;
INSERT INTO links VALUES ('db', 'disk');
ROLLBACK TO SAVEPOINT before_duplicate;
SELECT COUNT(*) FROM links;
ROLLBACK;
```

PostgreSQL reports a duplicate key. The count is still 3. The final rollback removes the practice changes.
Exit with \q. Check that you can name both fields that made the pair unique.
If you keep a practice repository, record a diagram and the rows from your own query.
