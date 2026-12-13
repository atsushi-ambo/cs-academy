# Hands-on · compare pagination stability and gateway routing

This is optional. Use any terminal with Python 3 installed.

## 1. Watch offset pagination duplicate a row on insert

```sh
python3 -c '
rows = [5, 4, 3, 2, 1]
page1_offset = rows[0:2]
rows.insert(0, 6)  # new item arrives
page2_offset = rows[2:4]
print("offset page1:", page1_offset, "page2:", page2_offset)

last_id = page1_offset[-1]
page2_cursor = [r for r in rows if r < last_id][:2]
print("cursor page2:", page2_cursor)
'
```

Notice `4` appears twice with `offset`, while `cursor` (`r < 4`) cleanly advances to `[3, 2]`.

## 2. Test longest-prefix gateway route matching

```sh
python3 -c '
routes = {"/api": "legacy", "/api/v2": "v2-core", "/api/v2/orders": "orders-svc"}
path = "/api/v2/orders/99"
matches = [p for p in routes if path == p or path.startswith(p + "/")]
best = max(matches, key=len)
print("matched:", best, "->", routes[best])
'
```

Verify `/api/v2/orders` wins over `/api/v2` and `/api`.

- [ ] Run the pagination snippet and confirm offset duplicates `4` while cursor does not.
- [ ] Run the gateway snippet and confirm longest-prefix selects `orders-svc`.
