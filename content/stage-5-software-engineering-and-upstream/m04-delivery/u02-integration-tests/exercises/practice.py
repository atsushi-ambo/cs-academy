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
    raise NotImplementedError


def check_round_trip(save, load, path):
    raise NotImplementedError


def publish_snapshot(checks, path):
    raise NotImplementedError
