# Inspect systemd services and journald logs

These optional commands run on any Linux VM or machine using systemd (they are not graded).

## 1. Check service status

```sh
systemctl list-units --type=service --state=running
systemctl status ssh.service --no-pager
```

Look for `Loaded:` (unit file path and enabled state) and `Active: active (running)`.

## 2. Read the effective unit file

```sh
systemctl cat ssh.service
```

Check `ExecStart=` and `Restart=` in the `[Service]` section.

## 3. Query structured logs with journalctl

```sh
journalctl -u ssh.service -n 20 --no-pager
journalctl -u ssh.service -p err --since "1 hour ago" --no-pager
```

Compare unfiltered logs with `-p err` (priorities 0–3).

## Check your notes
- Note the difference between `systemctl enable` and `systemctl start`.
- Record which command reloads changed unit files (`sudo systemctl daemon-reload`).
