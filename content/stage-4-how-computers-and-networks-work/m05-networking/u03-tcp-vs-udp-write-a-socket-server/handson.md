# Hands-on at home

Save the code as `socket_lab.py`. Run `python3 socket_lab.py` outside the app.
It uses temporary ports on your computer. Both clients and both servers stay on loopback.

```python
import socket

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
    server.bind(("127.0.0.1", 0))
    server.listen(1)
    server.settimeout(2)
    with socket.create_connection(server.getsockname(), timeout=2) as client:
        with server.accept()[0] as conn:
            conn.settimeout(2)
            client.sendall(b"sta")
            client.sendall(b"tus\n")
            client.shutdown(socket.SHUT_WR)
            request = b""
            while b"\n" not in request:
                chunk = conn.recv(3)
                if chunk == b"":
                    break
                request += chunk
            if request == b"status\n":
                conn.sendall(b"OK\n")
            else:
                conn.sendall(b"ERR\n")
        reply = b""
        while True:
            chunk = client.recv(8)
            if chunk == b"":
                break
            reply += chunk
        print("TCP", reply.decode("ascii").strip())

with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as server:
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as client:
        server.bind(("127.0.0.1", 0))
        server.settimeout(2)
        client.settimeout(2)
        client.sendto(b"", server.getsockname())
        payload, sender = server.recvfrom(64)
        server.sendto(b"ack:" + payload, sender)
        reply, peer = client.recvfrom(64)
        print("UDP", reply.decode("ascii"))
```

Expected lines are `TCP OK` and `UDP ack:`. Port 0 asks the OS to pick a free port.
`shutdown(socket.SHUT_WR)` ends only the client's sending direction. It can still read.
The TCP receiver reads at most three bytes each time, so the request must span multiple reads.
Now remove `\n` from the request's second `sendall`. The TCP result becomes `TCP ERR` after EOF.
The UDP reply stays the same. The `with` blocks close all sockets automatically.

- [ ] I can find the two TCP sockets on the server side.
- [ ] I saw a TCP request span multiple reads and a UDP datagram carry zero bytes.
