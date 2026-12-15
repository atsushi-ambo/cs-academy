# At home: inspect OS page size and process memory

Check your system's page size (4096 bytes on x86-64 Linux, often 16384 bytes on Apple Silicon macOS):

```sh
getconf PAGESIZE
```

Inspect virtual size (VSZ) vs resident physical RAM (RSS) of your current shell:

```sh
ps -p "$$" -o pid,vsz,rss,comm
```

- [ ] Note your machine's page size from `getconf PAGESIZE`.
- [ ] Compare `VSZ` (virtual memory mapped) with `RSS` (physical frames actually in RAM) and notice `VSZ` is much larger than `RSS`.
- [ ] On Linux, optionally inspect `/proc/$$/maps` (`head -n 10 /proc/$$/maps`) to see virtual address ranges and `r-xp` / `rw-p` permissions.
