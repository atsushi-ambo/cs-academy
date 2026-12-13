def book_with_optimistic_lock(room_state, quantity, expected_version):
    if (
        type(quantity) is not int
        or quantity <= 0
        or type(expected_version) is not int
        or expected_version < 0
    ):
        raise ValueError("Invalid booking parameters")
    if room_state["version"] != expected_version:
        return {
            "status": "conflict",
            "available": room_state["available"],
            "version": room_state["version"],
        }
    if room_state["available"] < quantity:
        return {
            "status": "sold_out",
            "available": room_state["available"],
            "version": room_state["version"],
        }
    room_state["available"] -= quantity
    room_state["version"] += 1
    return {
        "status": "booked",
        "available": room_state["available"],
        "version": room_state["version"],
    }


def active_held_seats(holds, now_ts):
    if type(now_ts) is not int or now_ts < 0:
        raise ValueError("now_ts must be a non-negative int")
    total = 0
    for hold in holds:
        status = hold["status"]
        if status == "confirmed":
            total += hold["seats"]
        elif status == "held" and hold["expires_at"] > now_ts:
            total += hold["seats"]
    return total


def confirm_reservation(reservations, idempotency_key, hold_id, total_cents):
    if (
        not isinstance(idempotency_key, str)
        or not idempotency_key
        or not isinstance(hold_id, str)
        or not hold_id
        or type(total_cents) is not int
        or total_cents <= 0
    ):
        raise ValueError("Invalid reservation parameters")
    if idempotency_key in reservations:
        saved = reservations[idempotency_key]
        if saved["hold_id"] != hold_id or saved["total_cents"] != total_cents:
            raise ValueError("Idempotency key mismatch")
        return {**saved, "replayed": True}
    record = {
        "idempotency_key": idempotency_key,
        "hold_id": hold_id,
        "total_cents": total_cents,
        "status": "confirmed",
    }
    reservations[idempotency_key] = record
    return {**record, "replayed": False}
