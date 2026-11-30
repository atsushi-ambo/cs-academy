import json


def parse_sample(line):
    def reject_constant(value):
        raise ValueError(f"invalid JSON constant: {value}")

    data = json.loads(line, parse_constant=reject_constant)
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


def main(argv, stdin, stdout, stderr):
    if argv != ["--summary"]:
        print("usage: health --summary", file=stderr)
        return 2

    samples = []
    for number, line in enumerate(stdin, start=1):
        if not line.strip():
            continue
        try:
            samples.append(parse_sample(line))
        except ValueError:
            print(f"invalid sample at line {number}", file=stderr)
            return 2

    if not samples:
        print("no samples", file=stderr)
        return 2

    healthy, unhealthy = summarize_samples(samples)
    print(f"healthy={healthy} unhealthy={unhealthy}", file=stdout)
    if unhealthy:
        return 1
    return 0
