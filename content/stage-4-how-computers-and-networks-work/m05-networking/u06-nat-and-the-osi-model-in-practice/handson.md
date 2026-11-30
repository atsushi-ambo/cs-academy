# Hands-on at home

Run this read-only socket report with curl. Exact addresses depend on your network.

```sh
curl -4 --noproxy '*' --max-time 10 -sS -o /dev/null -w '%{local_ip} %{local_port} %{remote_ip} %{remote_port}\n' https://example.com/
```

The four fields are your socket IP and port, then the peer IP and port.
A private socket IP may start with `10.`, `192.168.`, or `172.16.` through `172.31.`.
Check your router's own status page if you have access. Compare its outside address with the local field.
An upstream router might translate the address again. This report alone cannot show the saved port mapping.

Now compare with the local address used for loopback. If no service listens on port 1, use this example.

```sh
curl --noproxy '*' --max-time 2 -sS http://127.0.0.1:1/
```

Expect a local connection failure. A loopback request does not go through your gateway.

- [ ] I can identify the local address and port.
- [ ] I can explain why the outside port might be different.
