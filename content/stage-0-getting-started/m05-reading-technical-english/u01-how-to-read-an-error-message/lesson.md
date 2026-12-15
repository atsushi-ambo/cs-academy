# How to read an error message

## Why
A Python **traceback** looks scary at first, but it is actually a clear map telling you *what* broke and *where* it broke.

## Map
```text
Traceback (most recent call last):        <-- 1. Read from the BOTTOM up!
  File "/app/main.py", line 12, in main   <-- 3. Your file and line number
    return parse_port(cfg)
  File "/app/main.py", line 5, in parse_port
    return int(cfg["port"])
KeyError: 'port'                          <-- 2. Error type + message (START HERE)
```

## Example
Read the last line first: `KeyError: 'port'`.
- **Error type**: `KeyError` (a missing dictionary key).
- **Message**: `'port'` (the exact key that was missing).
- **Location**: `/app/main.py`, line 5, inside `parse_port`.

## Common mistake
Skimming only the top line (`Traceback (most recent call last):`) or panicking at library paths instead of jumping to the bottom line and finding the last frame in **your own** project folder.

## At work
When sharing a bug with a teammate, always paste the full traceback — especially the last line and the file/line number — rather than saying "it didn't work".

## Summary
Read Python tracebacks from the bottom up: error type and message first, then the last frame inside your own code.
