# Designing tables: keys and normalization

## Why

A table is a promise about your data. If a team email is copied onto every server row, one change must be repeated 200 times, and one missed row makes the data disagree with itself. Good table design stores each fact once and lets the database refuse bad rows.

## Picture

```text
Flat (denormalized)                         Split (normalized)
hostname | team  | team_email                teams                 servers
web-01   | ops   | ops@x.com                 id | name | email      id | hostname | team_id
web-02   | ops   | ops@x.com        --->      1 | ops  | ops@x.com   1 | web-01   | 1
web-03   | ops   | ops@x.com                                         2 | web-02   | 1
                                                                      3 | web-03   | 1
servers.team_id  --->  teams.id    (foreign key: points at a primary key)
```

Text description: on the left, the same email is stored three times. On the right, the email is stored once in teams, and each server holds a team_id that points to it. The foreign key makes the database check that the team exists.

## Example

```sql
CREATE TABLE teams (
  id    INTEGER PRIMARY KEY,
  name  TEXT NOT NULL UNIQUE
);
CREATE TABLE servers (
  id        INTEGER PRIMARY KEY,
  hostname  TEXT NOT NULL UNIQUE,
  team_id   INTEGER NOT NULL REFERENCES teams(id),
  cpu_cores INTEGER NOT NULL CHECK (typeof(cpu_cores) = 'integer' AND cpu_cores > 0)
);
```

In Python, run `PRAGMA foreign_keys = ON` first on every new connection.

## The normal forms

- 1NF: each cell holds one atomic value. No comma lists such as "a,b,c", and no tag1, tag2, tag3 columns.
- 2NF: with a key made of two columns, every other column depends on the whole key, not on half of it.
- 3NF: columns depend on the key only, not on other non-key columns. team_email depends on the team, not on the server.

## Common mistakes

- Forgetting PRAGMA foreign_keys = ON. SQLite then ignores every foreign key.
- Running UPDATE or DELETE without WHERE. It changes every row.
- Storing a list in one text cell. You cannot filter or count it safely.
- Thinking UNIQUE blocks several NULLs. In SQLite it does not.
- Over-splitting. Tables that need five joins for a simple page are also a design problem.

## Real-world use

Inventory, ticket, and billing databases all rely on keys and constraints. Migrations and schema reviews check them every time.

## Summary

Pick a primary key. Add NOT NULL, UNIQUE, and CHECK for the rules you know. Use a foreign key for each link, and turn the checking on. Store each fact once. Always give UPDATE and DELETE a WHERE.
