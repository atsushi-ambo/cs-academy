# Services, logs, and systemd

## Why
Production apps run unattended on Linux servers. `systemd` keeps them alive across crashes and reboots, while `journald` collects their logs in one searchable place.

## Anatomy of a systemd service

```ini
[Unit]
Description=Notes API
After=network.target

[Service]
User=notes
WorkingDirectory=/srv/notes
ExecStart=/srv/notes/.venv/bin/uvicorn app:app --host 127.0.0.1 --port 8000
Restart=on-failure
RestartSec=3

[Install]
WantedBy=multi-user.target
```

- `[Unit]` sets description and ordering (`After=`).
- `[Service]` defines who runs the process, where, how, and when to restart it.
- `[Install]` tells `systemctl enable` which boot target should start the service.

## Syslog priorities in journalctl
Lower numbers mean higher severity:

| Priority | Name | Typical use |
| --- | --- | --- |
| 0–2 | emerg / alert / crit | System unusable or critical failure |
| 3 | err | Application or service error |
| 4 | warning | Recoverable problem |
| 6 | info | Normal operational events |
| 7 | debug | Verbose diagnostics |

`journalctl -u notes-api.service -p err -n 50` shows the last 50 messages with priority `<= 3`.

## Common mistakes
- Editing a unit file without running `sudo systemctl daemon-reload` before `systemctl restart`.
- Confusing `systemctl start` (start now) with `systemctl enable` (start on boot).
- Assuming `Restart=on-failure` restarts after exit code `0`.

## Summary
Use `systemctl status` for current state and exit code, `systemctl cat` to verify the active unit definition, and `journalctl -u <unit> -p err` to find why a process crashed.
