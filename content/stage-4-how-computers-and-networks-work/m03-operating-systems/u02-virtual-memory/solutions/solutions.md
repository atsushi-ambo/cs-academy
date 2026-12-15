# Practice solutions

## `mmu_translate`

Split `vaddr` with `divmod(vaddr, page_size)`. Check presence first (`page_fault`), then check `write and not writable` (`protection_fault`), and otherwise return `("ok", pfn * page_size + offset)`.

## `simulate_tlb`

Maintain a FIFO list of cached VPNs bounded by `capacity`. For each address, compute `vpn = vaddr // page_size`; count a hit if present, or count a miss, evict `tlb.pop(0)` when full, and append `vpn`.
