def read_ticket(tickets, ticket_id):
    if ticket_id not in tickets:
        return 404, {"error": "not found"}
    return 200, {"id": ticket_id, "title": tickets[ticket_id]}


def create_ticket(tickets, ticket_id, title):
    tickets[ticket_id] = title
    return 201, {"Location": f"/tickets/{ticket_id}"}


def delete_ticket(tickets, ticket_id):
    if ticket_id not in tickets:
        return 404, {"error": "not found"}
    del tickets[ticket_id]
    return 204, None
