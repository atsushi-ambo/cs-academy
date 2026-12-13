# Run a 60-second Linux resource check

These optional commands run on any Linux VM or container host (not graded).

## 1. Check disk blocks and inodes

```sh
df -h
df -i
```

Verify whether any mount exceeds 85% block usage or 85% inode usage.

## 2. Check memory and swap

```sh
free -m
```

Compare the `free` column with the `available` column and note how much memory sits in `buff/cache`.

## 3. Check CPU cores and load average

```sh
nproc
uptime
ps aux --sort=-%cpu | head -n 6
```

Divide the 1-minute load average by `nproc`. Values above `1.0` per core indicate CPU or I/O wait saturation.

## Check your notes
- Record your host's core count and current load average.
- Confirm whether `available` memory is above 20% of total RAM.
