# Virtual memory

## Why

Virtual memory gives every process the illusion of a private, contiguous address space while allowing the OS to share physical RAM safely across dozens of programs.

## Diagram

```text
Virtual Address (e.g. 4100, page_size = 4096)
  +-----------+-----------+
  |  VPN = 1  | offset = 4|
  +-----------+-----------+
        |
        v  (TLB / Page Table: VPN 1 -> PFN 9)
  +-----------+-----------+
  |  PFN = 9  | offset = 4|  --> Physical Address = 9*4096 + 4 = 36868
  +-----------+-----------+
```

## Example

Two processes both read `vaddr = 0x1000`:
- Process A's page table maps VPN `1 -> PFN 12`.
- Process B's page table maps VPN `1 -> PFN 45`.
Neither process can see the other's RAM.

## Common mistakes

- Thinking the offset changes during translation; only the VPN is replaced by the PFN.
- Confusing a valid lazy page fault (OS loads page from disk) with an invalid access / protection fault (OS sends `SIGSEGV`).

## Real-world use

Copy-on-write `fork()`, memory-mapped files (`mmap`), and container memory limits all rely on page tables and protection bits.

## Summary

The MMU splits virtual addresses into `(VPN, offset)`, caches hot translations in the TLB, and uses per-process page tables to enforce isolation and protection.
