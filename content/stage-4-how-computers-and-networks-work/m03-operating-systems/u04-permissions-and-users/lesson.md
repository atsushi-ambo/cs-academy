# Permissions and users

## Why

Unix multi-user security rests on UIDs, GIDs, and 9-bit file permissions. Understanding octal modes, matching order, and `umask` prevents accidental data exposure and broken deployments.

## Diagram

```text
Octal mode:   0o  7    5    0
Binary:          111  101  000
Symbolic:        rwx  r-x  ---
Applies to:     owner group other
```

## Example

```sh
id                  # show your uid and groups
umask               # typically 0022
touch secret.txt    # created as 0644 (0666 & ~0022)
chmod 600 secret.txt
ls -l secret.txt    # -rw-------
```

## Common mistakes

- Assuming Unix takes the union of owner + group + other permissions; it only checks the single most-specific matching category.
- Subtracting `umask` instead of masking with `default_mode & ~umask`.
- Leaving private keys or `.env` files world-readable (`0644`).

## Real-world use

Web servers, databases, and containers drop root privileges and run as unprivileged service users with tight `0600`/`0640` permissions on credentials.

## Summary

Unix checks root, then owner, then group, then other using 3-bit `rwx` octets (`4/2/1`), and `umask` strips bits from newly created files via `default & ~umask`.
