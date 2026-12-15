# What a container is

## Why
Before writing Dockerfiles or deploying to Kubernetes, you need an accurate mental model of what a container actually is. Without it, debugging networking, OOM kills, and disappearing files feels like magic.

## Containers vs Virtual Machines

```text
Virtual Machine:  [App] -> [Guest OS + Kernel] -> [Hypervisor] -> [Host Kernel]
Container:        [App] -> [Namespaces + cgroups + OverlayFS]  -> [Host Kernel]
```

Containers share the host Linux kernel. That is why they start in milliseconds and use far less memory than VMs.

## The three Linux building blocks
1. **Namespaces** isolate visibility: `pid` (process IDs), `net` (IPs & ports), `mnt` (filesystem), `uts` (hostname), `user` (UID mapping).
2. **cgroups** enforce resource limits: `--memory`, `--cpus`, `--pids-limit`.
3. **OverlayFS** merges read-only image layers with a top writable container layer using copy-on-write and whiteouts for deletions.

## Ephemeral vs persistent storage
Anything written to the container's writable layer disappears when the container is removed (`docker rm`). Mount a **volume** for databases or user uploads that must outlive container restarts and upgrades.

## Summary
A container is an isolated Linux process with its own view (namespaces), resource budget (cgroups), and layered filesystem (OverlayFS).
