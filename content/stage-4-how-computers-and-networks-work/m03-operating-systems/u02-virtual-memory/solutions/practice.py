def mmu_translate(page_table, page_size, vaddr, write=False):
    vpn, offset = divmod(vaddr, page_size)
    if vpn not in page_table:
        return "page_fault", None
    pfn, writable = page_table[vpn]
    if write and not writable:
        return "protection_fault", None
    return "ok", pfn * page_size + offset


def simulate_tlb(vaddrs, page_size, capacity):
    tlb = []
    hits = 0
    misses = 0
    for vaddr in vaddrs:
        vpn = vaddr // page_size
        if vpn in tlb:
            hits += 1
        else:
            misses += 1
            if len(tlb) == capacity:
                tlb.pop(0)
            tlb.append(vpn)
    return hits, misses
