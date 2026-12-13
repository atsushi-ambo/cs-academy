def book_with_optimistic_lock(room_state, quantity, expected_version):
    raise NotImplementedError


def active_held_seats(holds, now_ts):
    raise NotImplementedError


def confirm_reservation(reservations, idempotency_key, hold_id, total_cents):
    raise NotImplementedError
