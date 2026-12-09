def clean_hostnames(names):
    return [name.strip().lower() for name in names if name.strip()]


def label_latencies(times_ms, limit_ms):
    return ["slow" if ms > limit_ms else "ok" for ms in times_ms]


def flatten_even(matrix):
    return [n for row in matrix for n in row if n % 2 == 0]
