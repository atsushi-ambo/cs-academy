import json


def parse_sample(line):
    data = json.loads(line)
    if not isinstance(data, dict):
        raise ValueError("expected object")
    host = data.get("host")
    status = data.get("status")
    if not isinstance(host, str) or not host.strip():
        raise ValueError("bad host")
    if type(status) is not int or not 100 <= status <= 599:
        raise ValueError("bad status")
    return host.strip(), status


def summarize_samples(samples):
    healthy = 0
    for host, status in samples:
        if 200 <= status < 300:
            healthy += 1
    return healthy, len(samples) - healthy
