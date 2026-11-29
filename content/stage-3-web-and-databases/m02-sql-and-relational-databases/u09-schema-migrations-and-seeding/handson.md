# Optional home lab: extend a PostgreSQL table

Open a separate practice database with psql -X -qAt name_of_practice_database.
Those flags skip startup settings and print rows without headings. Create practice-only temporary tables.

```sql
CREATE TEMP TABLE servers (id text PRIMARY KEY, label text NOT NULL);
CREATE TEMP TABLE schema_history (version integer PRIMARY KEY);
INSERT INTO servers VALUES ('db', 'Custom');
INSERT INTO schema_history VALUES (1);
BEGIN;
ALTER TABLE servers ADD COLUMN region text NOT NULL DEFAULT 'unknown';
INSERT INTO schema_history VALUES (2);
COMMIT;
SELECT region FROM servers WHERE id = 'db';
```

Expect unknown for the existing row. The transaction commits the column and migration id together.

```sql
INSERT INTO servers (id, label) VALUES ('db', 'Demo'), ('web', 'Demo')
ON CONFLICT (id) DO NOTHING;
INSERT INTO servers (id, label) VALUES ('db', 'Demo'), ('web', 'Demo')
ON CONFLICT (id) DO NOTHING;
SELECT label FROM servers WHERE id = 'db';
SELECT COUNT(*) FROM servers;
```

Expect Custom and 2. Now try a change you choose to cancel.

```sql
BEGIN;
ALTER TABLE servers ADD COLUMN owner text;
INSERT INTO schema_history VALUES (3);
ROLLBACK;
SELECT version FROM schema_history ORDER BY version;
```

Expect 1 and 2 on separate lines. There is no committed version 3. Run the psql command \d servers to check the columns.
You should see region and no owner. Exit psql with \q; your temporary tables go away.
Check that you can explain the difference between the column change and the seed rows.
If you keep a practice repository, record the plan and actual outputs in your own lab log.
