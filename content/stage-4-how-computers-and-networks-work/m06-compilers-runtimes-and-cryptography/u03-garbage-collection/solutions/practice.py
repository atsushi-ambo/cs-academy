def refcount_reclaim(heap, roots):
    rc = {k: 0 for k in heap}
    for r in roots:
        if r in rc:
            rc[r] += 1
    for children in heap.values():
        for ch in children:
            if ch in rc:
                rc[ch] += 1

    freed = set()
    zero = [k for k, count in rc.items() if count == 0]
    while zero:
        obj = zero.pop()
        if obj in freed:
            continue
        freed.add(obj)
        for ch in heap[obj]:
            if ch in rc:
                rc[ch] -= 1
                if rc[ch] == 0:
                    zero.append(ch)
    return freed


def mark_and_sweep(heap, roots):
    live = set()
    stack = []
    for r in roots:
        if r in heap and r not in live:
            live.add(r)
            stack.append(r)
    while stack:
        obj = stack.pop()
        for ch in heap[obj]:
            if ch in heap and ch not in live:
                live.add(ch)
                stack.append(ch)
    garbage = set(heap) - live
    return (live, garbage)


def find_leaked_cycles(heap, roots):
    live = set()
    stack = []
    for r in roots:
        if r in heap and r not in live:
            live.add(r)
            stack.append(r)
    while stack:
        obj = stack.pop()
        for ch in heap[obj]:
            if ch in heap and ch not in live:
                live.add(ch)
                stack.append(ch)
    garbage = set(heap) - live

    rc = {k: 0 for k in heap}
    for r in roots:
        if r in rc:
            rc[r] += 1
    for children in heap.values():
        for ch in children:
            if ch in rc:
                rc[ch] += 1
    freed = set()
    zero = [k for k, count in rc.items() if count == 0]
    while zero:
        obj = zero.pop()
        if obj in freed:
            continue
        freed.add(obj)
        for ch in heap[obj]:
            if ch in rc:
                rc[ch] -= 1
                if rc[ch] == 0:
                    zero.append(ch)
    return garbage - freed
