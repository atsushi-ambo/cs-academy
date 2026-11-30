def wait_child(children, pid):
    if pid not in children:
        return "missing", None
    status = children[pid]
    if status is None:
        return "pending", None
    del children[pid]
    return "done", status


def pipe_read(pipe, limit):
    buffer = pipe["buffer"]
    if buffer:
        part = buffer[:limit]
        pipe["buffer"] = buffer[limit:]
        return "data", part
    if pipe["writers"] == 0:
        return "eof", ""
    return "wait", ""


def pipe_trace(writers, events):
    buffer = ""
    reads = []
    for event, value in events:
        if event == "write":
            buffer += value
        elif event == "close":
            writers -= 1
        elif buffer:
            reads.append(("data", buffer[:value]))
            buffer = buffer[value:]
        elif writers:
            reads.append(("wait", ""))
        else:
            reads.append(("eof", ""))
    return reads
