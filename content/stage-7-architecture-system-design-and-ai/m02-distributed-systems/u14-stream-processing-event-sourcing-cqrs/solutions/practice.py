def tumble_window_sum(events, window_size):
    totals = {}
    for event_time, amount in events:
        bucket = (event_time // window_size) * window_size
        totals[bucket] = totals.get(bucket, 0) + amount
    return totals


def rebuild_account_state(events):
    balance = 0
    applied = 0
    for event in events:
        kind = event["type"]
        amount = event["amount"]
        if kind == "deposit":
            balance += amount
            applied += 1
        elif kind == "withdraw" and balance >= amount:
            balance -= amount
            applied += 1
    return {"balance": balance, "applied": applied}


def apply_idempotent_payments(balances, processed_ids, events):
    new_balances = dict(balances)
    new_processed = set(processed_ids)
    for event in events:
        eid = event["event_id"]
        if eid in new_processed:
            continue
        account = event["account"]
        new_balances[account] = new_balances.get(account, 0) + event["delta"]
        new_processed.add(eid)
    return new_balances, new_processed
