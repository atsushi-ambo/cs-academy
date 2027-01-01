def top_n_tags(tags, n):
    from collections import Counter

    if n <= 0:
        return []
    counts = Counter(tags)
    ranked = sorted(counts.items(), key=lambda pair: (-pair[1], pair[0]))
    return [tag for tag, _ in ranked[:n]]


def group_ports_by_host(entries):
    from collections import defaultdict

    groups = defaultdict(list)
    for host, port in entries:
        groups[host].append(port)
    return dict(groups)


def rolling_last(items, size):
    from collections import deque

    if size <= 0:
        return []
    return list(deque(items, maxlen=size))
