def run_orchestrated_saga(steps):
    raise NotImplementedError


def record_order_with_outbox(conn, order_id, total_cents, event_type):
    raise NotImplementedError


def relay_pending_outbox(conn, publish_fn, limit):
    raise NotImplementedError
