# Status codes, headers, cookies

## Why

An HTTP response tells the client three things: whether the request succeeded (status code), metadata about how to handle the payload (headers), and small pieces of state the browser should remember (cookies).

## Status code families

- **2xx (Success)**: `200 OK`, `201 Created`, `204 No Content`.
- **3xx (Redirection)**: `301 Moved Permanently`, `302 Found`, `304 Not Modified`. Redirects pair with a `Location` header.
- **4xx (Client error)**: `400 Bad Request`, `401 Unauthorized`, `403 Forbidden`, `404 Not Found`.
- **5xx (Server error)**: `500 Internal Server Error`, `502 Bad Gateway`, `503 Service Unavailable`.

## Headers

Header names are case-insensitive (`Content-Type` and `content-type` mean the same thing). Values often carry parameters separated by semicolons:

```text
Content-Type: application/json; charset=utf-8
Cache-Control: max-age=60, public
```

Splitting on `;` and taking the first part gives the media type (`application/json`).

## Cookies

HTTP is stateless by default. A server sends `Set-Cookie` in a response to store a key/value pair in the browser:

```text
Set-Cookie: session_id=abc123; Path=/; HttpOnly; Secure; SameSite=Lax
```

On later requests, the browser sends matching cookies back in a single `Cookie` header:

```text
Cookie: session_id=abc123; theme=dark
```

- `HttpOnly` blocks `document.cookie` in JavaScript, reducing XSS impact.
- `Secure` restricts the cookie to HTTPS connections.
- `SameSite=Lax` or `Strict` helps defend against CSRF.

## Common mistakes

- Treating header names as case-sensitive.
- Returning `200 OK` with an error JSON body instead of an accurate `4xx` or `5xx` code.
- Forgetting `HttpOnly` or `Secure` on session cookies.
