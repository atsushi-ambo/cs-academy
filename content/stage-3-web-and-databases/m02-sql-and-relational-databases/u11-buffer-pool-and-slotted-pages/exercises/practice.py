def simulate_clock_replacer(capacity, accesses):
    """Simulate a CLOCK (second-chance) buffer pool replacer.

    Deterministic rules:
    - Maintain a circular list of `capacity` frames (initially empty) and a
      clock hand starting at index 0.
    - If `capacity <= 0`, return [].
    - On a hit (page already in a frame), set that frame's reference bit to 1
      without moving the clock hand.
    - On a miss when an empty frame exists, place (page, ref=1) into the first
      empty frame (lowest index) without moving the clock hand.
    - On a miss when all frames are full, scan circularly from the clock hand:
      clear ref=1 -> 0 and advance hand until finding a frame with ref == 0.
      Evict that frame's page, record it, store (new_page, ref=1) there, and
      advance hand by 1 (modulo capacity).

    Return the list of evicted page IDs in eviction order.
    """
    raise NotImplementedError("Implement simulate_clock_replacer")


def pack_slotted_page(page_size, records, header_size=8, slot_size=4):
    """Pack variable-length records sequentially into slotted pages.

    Each page has `page_size - header_size` usable bytes. Each record of byte
    length `length` consumes `slot_size + length` bytes. If a single record
    exceeds `page_size - header_size - slot_size`, raise ValueError.

    When the current page cannot fit the next record, finalize it and open a
    new page. For empty `records`, return [].

    Return a list of dicts: [{"count": n, "free_bytes": f}, ...].
    """
    raise NotImplementedError("Implement pack_slotted_page")


def lru_k_evict(access_log, capacity, k):
    """Simulate LRU-K buffer pool eviction over `(page_id, timestamp)` tuples.

    Timestamps in `access_log` are increasing. Maintain up to `capacity`
    resident pages and keep per-page timestamp history across the entire log
    (even after eviction). If `capacity <= 0`, return []. If `k <= 0`, raise
    ValueError.

    On a miss when full, evict the resident page with the largest backward
    k-distance:
    - Pages with fewer than `k` prior accesses have backward k-distance
      float("inf"); tie-break among them by the oldest first access timestamp.
    - Otherwise tie-break by the smallest k-th most recent timestamp.

    Return the list of evicted page IDs in eviction order.
    """
    raise NotImplementedError("Implement lru_k_evict")
