def record_transfer(ledger, tx_id, from_account, to_account, amount_cents):
    raise NotImplementedError


def verify_ledger_balanced(ledger):
    raise NotImplementedError


def execute_idempotent_payment(idempotency_store, key, amount_cents):
    raise NotImplementedError
