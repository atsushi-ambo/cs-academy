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
