def collect_frames(chunks):
    parts = "".join(chunks).split("\n")
    return parts[:-1], parts[-1]


def dispatch(request):
    method = request["method"]
    args = request["args"]
    request_id = request["id"]
    if method == "ping":
        if not args:
            return {"id": request_id, "result": "pong"}
    elif method == "add":
        if len(args) == 2:
            return {"id": request_id, "result": args[0] + args[1]}
    else:
        return {"id": request_id, "error": "unknown method"}
    return {"id": request_id, "error": "wrong arguments"}


def deliver(pending, replies):
    delivered = []
    for reply in replies:
        request_id = reply["id"]
        if request_id in pending:
            delivered.append((pending[request_id], reply))
            del pending[request_id]
    return delivered
