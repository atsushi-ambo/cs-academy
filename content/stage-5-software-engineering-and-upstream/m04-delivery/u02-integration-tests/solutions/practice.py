import json


def save_json(path, data):
    with open(path, "w", encoding="utf-8") as stream:
        json.dump(data, stream)


def load_json(path):
    with open(path, encoding="utf-8") as stream:
        return json.load(stream)


def summarize(checks):
    failed = 0
    for label, ok in checks:
        if not ok:
            failed += 1
    return {"total": len(checks), "failed": failed}


def make_payload(hosts):
    return {"hosts": list(hosts), "total": len(hosts)}


def check_round_trip(save, load, path):
    fixture = {"hosts": ["db", "edge"], "failed": 1}
    save(path, fixture)
    result = load(path)
    assert result == fixture and type(result["failed"]) is int


def publish_snapshot(checks, path):
    save_json(path, summarize(checks))
    return load_json(path)
