# Solutions

## `check_host`

Check for a missing row first so the caller can verify a new host separately. Time is O(1) on average and extra space is O(1) for fixed-size labels.

## `allowed_key`

Membership checks the exact labels for one account. Time is O(k) for k keys in that account. Extra space is O(1).

## `login_outcome`

Host trust comes first so user authentication cannot override it. There are at most three checks. Time and extra space are O(1).

## Next practice

- Host Key Rotation Log
- Account Key Inventory
