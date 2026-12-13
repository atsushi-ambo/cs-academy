def read_via_pointer(mem, base, elem_size, count):
    return [mem[base + i * elem_size] for i in range(count)]


def follow_chain(mem, start_ptr, hops):
    curr = start_ptr
    for _ in range(hops):
        if curr is None or curr not in mem:
            return None
        curr = mem[curr]
    return curr
