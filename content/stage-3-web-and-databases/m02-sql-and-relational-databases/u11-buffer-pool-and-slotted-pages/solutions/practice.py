def simulate_clock_replacer(capacity, accesses):
    """Simulate a CLOCK (second-chance) buffer pool replacer."""
    if capacity <= 0:
        return []
    frames = [None] * capacity
    hand = 0
    evicted = []
    for page in accesses:
        hit = False
        for i, slot in enumerate(frames):
            if slot is not None and slot[0] == page:
                frames[i] = (page, 1)
                hit = True
                break
        if hit:
            continue
        empty_idx = None
        for i, slot in enumerate(frames):
            if slot is None:
                empty_idx = i
                break
        if empty_idx is not None:
            frames[empty_idx] = (page, 1)
            continue
        while True:
            cur_page, ref = frames[hand]
            if ref == 1:
                frames[hand] = (cur_page, 0)
                hand = (hand + 1) % capacity
            else:
                evicted.append(cur_page)
                frames[hand] = (page, 1)
                hand = (hand + 1) % capacity
                break
    return evicted


def pack_slotted_page(page_size, records, header_size=8, slot_size=4):
    """Pack variable-length records sequentially into slotted pages."""
    if not records:
        return []
    usable = page_size - header_size
    pages = []
    count = 0
    free_bytes = usable
    for length in records:
        cost = slot_size + length
        if cost > usable:
            raise ValueError("Record exceeds single page capacity")
        if cost > free_bytes:
            pages.append({"count": count, "free_bytes": free_bytes})
            count = 0
            free_bytes = usable
        count += 1
        free_bytes -= cost
    pages.append({"count": count, "free_bytes": free_bytes})
    return pages


def lru_k_evict(access_log, capacity, k):
    """Simulate LRU-K buffer pool eviction over `(page_id, timestamp)` tuples."""
    if capacity <= 0:
        return []
    if k <= 0:
        raise ValueError("k must be positive")
    frames = []
    history = {}
    evicted = []
    for page, ts in access_log:
        if page not in frames and len(frames) == capacity:
            victim = min(
                frames,
                key=lambda p: (
                    (0, history[p][0]) if len(history[p]) < k else (1, history[p][-k])
                ),
            )
            frames.remove(victim)
            evicted.append(victim)
        if page not in frames:
            frames.append(page)
        history.setdefault(page, []).append(ts)
    return evicted
