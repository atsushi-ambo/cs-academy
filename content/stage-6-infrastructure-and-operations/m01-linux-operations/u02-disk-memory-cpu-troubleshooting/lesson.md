# Disk, memory, and CPU troubleshooting

## Why
When an app slows down or crashes in production, a structured 60-second triage tells you immediately whether the bottleneck is disk, memory, or CPU.

## The USE Method
For each hardware resource, check:
1. **Utilization** — how full or busy is it?
2. **Saturation** — is work queueing up?
3. **Errors** — are operations failing?

## Quick command map

| Resource | Command | What to look at |
| --- | --- | --- |
| Disk blocks | `df -h` | Mounts at `>= 85%` |
| Disk inodes | `df -i` | Mounts at `>= 85%` (many small files) |
| Memory | `free -m` | `available` column (not `free`), swap usage |
| OOM events | `dmesg -T \| grep -i oom` | Killed process + exit code 137 (`128 + 9`) |
| CPU load | `uptime` + `nproc` | Load average > core count means saturation |
| Top processes | `ps aux --sort=-%cpu` / `--sort=-%mem` | Which PID consumes the resource |

## Common mistakes
- Panicking over low `free` memory while `available` is healthy (Linux caches disk pages in spare RAM).
- Checking `df -h` and forgetting `df -i` when `ENOSPC` happens.
- Treating load average `2.5` as overloaded on an 8-core server.

## Summary
Compare load average to `nproc`, read `available` memory instead of `free`, and check both `df -h` and `df -i` before jumping to conclusions.
