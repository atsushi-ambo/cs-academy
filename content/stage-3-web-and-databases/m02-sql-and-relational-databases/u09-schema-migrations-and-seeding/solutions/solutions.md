# Solutions: Schema migrations and seeding

## `pending_versions`

The prefix check catches gaps and unexpected ids. Each entry is copied or compared a limited number of times. For n declared entries, this uses O(n) time and space.

Next practice: Plan a Migration Sequence with a Missing Step.

## `backfill_rows`

A copy keeps old rows safe. A presence check keeps existing values. For r rows and f total fields, runtime and result space are O(r + f).

Next practice: Backfill a Missing Alert Severity.

## `seed_missing`

The map preserves existing edits and identities. For s seeds and a added rows, average runtime is O(s) for fixed-size ids. The map grows by O(a) and the loop uses O(1) extra space.

Next practice: Seed Missing Incident Categories.
