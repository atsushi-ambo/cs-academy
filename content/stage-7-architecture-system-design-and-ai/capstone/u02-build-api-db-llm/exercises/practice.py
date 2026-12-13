def init_and_upsert_ticket(conn, ticket_id, subject, body):
    raise NotImplementedError


def handle_create_ticket(conn, payload, llm_fn):
    raise NotImplementedError


def evaluate_triage(cases, predict_fn):
    raise NotImplementedError
