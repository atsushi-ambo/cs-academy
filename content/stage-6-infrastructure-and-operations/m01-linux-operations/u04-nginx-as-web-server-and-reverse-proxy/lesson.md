# NGINX as web server and reverse proxy

## Why
One address can serve saved pages and live app data. NGINX can handle both.

## Request flow

```text
browser -> NGINX -> static directory
                \-> upstream app
```

The browser reaches NGINX first. The chosen location sends the request to a file lookup or the app.

## Example

```python
path = "/api/seats"
print("/" + path[len("/api/"):])
```

Expected output:

```text
/seats
```

In a prefix location, proxy_pass with a URI replaces the matched prefix. Without a URI, the original path passes through in this lab.

## Common mistakes
/apiary.html starts with /api, but it does not start with /api/.
A proxy can connect successfully and still pass back the app's 404.

## Real-world use
A service can keep its app on loopback and serve a public site through NGINX.
Use access logs to find the failing path. Check error logs before changing the routing rules.

## Model explanation
If the app expects /seats, forwarding /api/seats can make the app reply with 404. I check the location and proxy_pass path. If the only upstream refuses the connection, NGINX can return 502.

## Summary
Choose a location, check the forwarded path, then use the status to find the failing part.
