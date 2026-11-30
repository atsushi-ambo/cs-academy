# At home: inspect your cache line size

Run these read-only commands on macOS.

```sh
sysctl hw.cachelinesize
sysctl -n hw.cachelinesize
```

On a machine with 64-byte lines, expect these two lines.

```text
hw.cachelinesize: 64
64
```

Your number may differ. Apple Silicon Macs usually print 128. Adding or removing `-n` changes the label, not the size.

On Linux with cache information exposed through sysfs, use this instead.

```sh
cat /sys/devices/system/cpu/cpu0/cache/index0/coherency_line_size
```

This prints the reported byte count for the cache at that path. The path can be absent.

- [ ] Read the byte count and explain why it differs from the four-byte model.
- [ ] With your reported size B, describe which line contains byte B minus 1 and which contains byte B.
