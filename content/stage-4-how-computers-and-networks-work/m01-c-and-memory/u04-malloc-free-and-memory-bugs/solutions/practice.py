def audit_heap(events):
    live = set()
    freed = set()
    errors = []
    for op, ptr in events:
        if op == "malloc":
            live.add(ptr)
            freed.discard(ptr)
        elif op in ("read", "write"):
            if ptr not in live:
                errors.append("use-after-free" if ptr in freed else "invalid-access")
        elif op == "free":
            if ptr is None:
                continue
            if ptr in live:
                live.remove(ptr)
                freed.add(ptr)
            elif ptr in freed:
                errors.append("double-free")
            else:
                errors.append("invalid-free")
    return {"errors": errors, "leaked": sorted(live)}


def first_fit_alloc(free_blocks, size):
    result = list(free_blocks)
    for idx, (start, length) in enumerate(result):
        if length >= size:
            if length == size:
                del result[idx]
            else:
                result[idx] = (start + size, length - size)
            return start, result
    return None, result
