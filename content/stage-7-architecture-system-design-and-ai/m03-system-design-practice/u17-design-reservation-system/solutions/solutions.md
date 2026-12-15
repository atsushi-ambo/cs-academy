# Solutions

## `book_with_optimistic_lock`

Validate `quantity` and `expected_version`, then check whether `room_state["version"]` still matches `expected_version`. If it does not, return `"conflict"` without mutating state. Otherwise verify `available >= quantity`, decrement `available`, increment `version`, and return `"booked"`. Runs in O(1) time.

## `active_held_seats`

Validate `now_ts`, then sum `hold["seats"]` for every `"confirmed"` hold and every `"held"` hold whose `expires_at > now_ts`. Expired holds (`expires_at <= now_ts`) and `"cancelled"` holds are ignored. Runs in O(N) time over `N` holds.

## `confirm_reservation`

Validate string keys and positive integer `total_cents`. If `idempotency_key` already exists in `reservations`, verify `hold_id` and `total_cents` match (raising `ValueError` on mismatch) and return a copy with `"replayed": True`. Otherwise store the confirmation and return it with `"replayed": False`. Runs in O(1) average time.

## Next practice

- Add a helper that atomically extends an active soft hold's `expires_at` on checkout activity
- Combine an overbooking buffer with `active_held_seats` to compute sellable hotel rooms
