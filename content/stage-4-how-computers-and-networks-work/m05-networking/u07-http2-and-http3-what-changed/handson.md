# Hands-on at home

Check the Features line of `curl --version` first. HTTP2 and HTTP3 show which versions this curl build supports.
The following commands make ordinary HTTPS requests without saving the page.

```sh
curl --noproxy '*' --max-time 10 --http1.1 -sS -o /dev/null -w '%{http_version} %{http_code}\n' https://www.cloudflare.com/
curl --noproxy '*' --max-time 10 --http2 -sS -o /dev/null -w '%{http_version} %{http_code}\n' https://www.cloudflare.com/
curl --noproxy '*' --max-time 10 --http3-only -sS -o /dev/null -w '%{http_version} %{http_code}\n' https://www.cloudflare.com/
```

A successful first run reports `1.1` followed by a status such as `200`.
The second can report `2`. On a successful third run, the first field is `3`.
A command may fail if this curl build, network, or endpoint cannot use the version.
Now replace `--http3-only` with `--http3`. The client can fall back to a TCP-based version.
Read the reported field to see which version actually worked.

- [ ] I can find the HTTP version in the report.
- [ ] I can explain why a request to try HTTP/3 can still use HTTP/2.
