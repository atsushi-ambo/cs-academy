# Schema migrations and seeding

## Why

A new version of an ops app needs a region field. Old server rows must still work after the update.

## Picture

```text
applied [1] + pending [2] --> run change 2 --> commit schema and history [1, 2]
                                         |
                                         +--> on failure, keep state at [1]
```

On success both changes are kept. On failure the old schema and its history stay together (PostgreSQL can undo schema changes like this).
Not every database can roll back a schema change. Some, such as MySQL, commit it at once. Check your own database.
A state-based tool starts with two schemas and plans a change to make them match.

## Example

```python
rows = {"db": "Custom"}
seeds = [("db", "Demo"), ("web", "Demo")]
for key, label in seeds:
    if key not in rows:
        rows[key] = label
print(rows["db"], rows["web"])
```

```text
Custom Demo
```

## Common mistakes

Check existing rows before adding a required column. Backfill the data or add a suitable default.
Do not record a migration before the change succeeds. Seed based on the id, even if the current value is empty.

## At work

Review schema differences before deploying a new app. Try updates on practice data, and plan for old app versions that may still run.
A small stable seed list can add new options while keeping changes made by users.

## Summary

Plan the change, keep old data useful, and record success with the schema update. Use stable ids for seed retries.
