# Hands-on at home

Use curl to read an HTTP response without examining lower-layer packets. This activity is optional.

```sh
curl --http1.1 --noproxy '*' --max-time 10 -sS -o /dev/null -w '%{http_version} %{http_code}\n' https://example.com/
```

The output has two fields, such as `1.1 200`. The site and network can change the status.
The first field is the HTTP version. The second is the HTTP status.

Now try the same command against `http://127.0.0.1:1/` if you have no service on local port 1.
Expect a connection error on stderr and status `000` in the report. Curl uses `000` when no status was received.
This is loopback traffic, so it does not need Ethernet.

- [ ] I can point to the two report fields.
- [ ] I can tell an HTTP status from a connection error.
