def lookup_room(rooms, room):
    return rooms.get(room, "unknown room")


def run_tool(rooms, name, room):
    if name != "lookup_room":
        raise ValueError("unknown tool")
    if not isinstance(room, str) or not room.strip():
        raise ValueError("invalid room")
    return lookup_room(rooms, room)


def make_observation(call_id, result):
    return {"kind": "observation", "id": call_id, "text": result}


def answer_visitor(question, rooms, model, limit):
    history = [{"kind": "visitor", "text": question}]
    for _ in range(limit):
        reply = model(history)
        if reply["kind"] == "answer":
            return reply["text"]
        try:
            result = run_tool(rooms, reply["name"], reply["room"])
        except ValueError:
            return "tool rejected"
        history.append(reply)
        history.append(make_observation(reply["id"], result))
    return "limit reached"
