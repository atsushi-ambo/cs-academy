# HTTP requests and responses

## Why

A status board asks a server for a short text file. HTTP lets both sides agree on what each message means.

## Picture

```text
client  -- GET /status.txt --> server
client  <-- 200 OK + ready --- server
```

The top arrow is the request. The bottom arrow is the server's response, with a status code and data.

## Example

The request line gives a method, target, and version. The response line gives a version and a status code.
A blank line separates the headers from the body.

```python
response = "HTTP/1.1 200 OK\r\nContent-Type: text/plain\r\n\r\nready"
opening, body = response.split("\r\n\r\n", 1)
print(opening.split("\r\n", 1)[0])
print(body)
```

It prints:

```text
HTTP/1.1 200 OK
ready
```

## Common mistakes

Keep the query string when you read the target. Split at the first blank line so the full body stays together.
A HEAD response has no body. The body can also be empty for other reasons, such as a 204 response.

## At work

Read the status before you use data from a service. curl can show the response headers as well as the body.
The lab model reads complete sample strings. A real HTTP library handles bytes and message length rules.

## Summary

Look at the method and target on the request. Look at status, headers, and body on the response.
