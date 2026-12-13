# Solutions: SQL anti-patterns

## `normalize_tags`

Splitting each comma-separated string, stripping whitespace, skipping empty entries, and deduplicating per post populates the normalized `post_tags` junction table so tags can be indexed and queried accurately.

## `author_post_counts`

A single `LEFT JOIN` with `COUNT(p.id)` (not `COUNT(*)`, which would count an author with zero posts as 1!) returns all author counts in one SQL round trip, eliminating the N+1 anti-pattern.

## `find_unassigned_tickets`

Using `WHERE assignee_id IS NULL` handles SQL three-valued logic correctly, and selecting only `title` avoids `SELECT *` fragility.
