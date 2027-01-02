def round_robin_schedule(jobs, quantum):
    """Simulate preemptive Round Robin scheduling where all jobs arrive at t=0."""
    from collections import deque

    if quantum <= 0:
        raise ValueError("quantum must be positive")
    queue = deque([name, burst] for name, burst in jobs)
    elapsed = 0
    completed = []
    while queue:
        name, remaining = queue.popleft()
        run = min(remaining, quantum)
        elapsed += run
        remaining -= run
        if remaining > 0:
            queue.append([name, remaining])
        else:
            completed.append((name, elapsed))
    return completed


def average_turnaround_sjf(jobs):
    """Compute average turnaround time for non-preemptive Shortest Job First."""
    if not jobs:
        return 0.0
    bursts = sorted(burst for _, burst in jobs)
    elapsed = 0
    total_turnaround = 0
    for burst in bursts:
        elapsed += burst
        total_turnaround += elapsed
    return round(total_turnaround / len(bursts), 2)


def count_page_faults(pages, capacity, policy):
    """Count total page faults for a reference string under the given policy."""
    from collections import OrderedDict, deque

    if capacity <= 0:
        raise ValueError("capacity must be positive")
    if policy not in ("fifo", "lru", "opt"):
        raise ValueError(f"unsupported policy: {policy}")

    faults = 0
    if policy == "fifo":
        queue = deque()
        resident = set()
        for page in pages:
            if page in resident:
                continue
            faults += 1
            if len(queue) == capacity:
                resident.remove(queue.popleft())
            queue.append(page)
            resident.add(page)
        return faults

    if policy == "lru":
        cache = OrderedDict()
        for page in pages:
            if page in cache:
                cache.move_to_end(page)
                continue
            faults += 1
            if len(cache) == capacity:
                cache.popitem(last=False)
            cache[page] = True
        return faults

    resident = []
    for idx, page in enumerate(pages):
        if page in resident:
            continue
        faults += 1
        if len(resident) == capacity:
            def _next_use(candidate):
                for j in range(idx + 1, len(pages)):
                    if pages[j] == candidate:
                        return j
                return float("inf")

            victim = max(resident, key=_next_use)
            resident.remove(victim)
        resident.append(page)
    return faults
