def record_transfer(ledger, tx_id, from_account, to_account, amount_cents):
    if (
        not isinstance(tx_id, str)
        or not tx_id
        or not isinstance(from_account, str)
        or not from_account
        or not isinstance(to_account, str)
        or not to_account
        or from_account == to_account
        or type(amount_cents) is not int
        or amount_cents <= 0
    ):
        raise ValueError("Invalid transfer parameters")
    debit = {"tx_id": tx_id, "account": from_account, "delta_cents": -amount_cents}
    credit = {"tx_id": tx_id, "account": to_account, "delta_cents": amount_cents}
    ledger.append(debit)
    ledger.append(credit)
    return [debit, credit]


def verify_ledger_balanced(ledger):
    totals = {}
    for entry in ledger:
        tx_id = entry["tx_id"]
        totals[tx_id] = totals.get(tx_id, 0) + entry["delta_cents"]
    return all(total == 0 for total in totals.values())


def execute_idempotent_payment(idempotency_store, key, amount_cents):
    if not isinstance(key, str) or not key or type(amount_cents) is not int or amount_cents <= 0:
        raise ValueError("Invalid payment parameters")
    if key in idempotency_store:
        saved = idempotency_store[key]
        if saved["amount_cents"] != amount_cents:
            raise ValueError("Idempotency key mismatch")
        return {**saved, "replayed": True}
    receipt = {"key": key, "amount_cents": amount_cents, "status": "charged"}
    idempotency_store[key] = receipt
    return {**receipt, "replayed": False}
