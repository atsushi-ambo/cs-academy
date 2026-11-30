def pending_versions(ordered, applied):
    start = len(applied)
    if ordered[:start] != applied:
        raise ValueError("applied migrations are not a prefix")
    return ordered[start:]


def backfill_rows(rows, column, default):
    filled = []
    for row in rows:
        updated = row.copy()
        if column not in updated:
            updated[column] = default
        filled.append(updated)
    return filled


def seed_missing(rows, seeds):
    count = 0
    for key, label in seeds:
        if key not in rows:
            rows[key] = label
            count += 1
    return count
