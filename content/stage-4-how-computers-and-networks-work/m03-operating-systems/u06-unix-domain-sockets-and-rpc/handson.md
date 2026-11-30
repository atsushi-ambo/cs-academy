# At home: make a local RPC call

Use Python 3.9 or newer on macOS or Linux. Save this script as `rpc.py` in your practice folder.
It runs both roles in one program so you can watch them take turns.
The socket path lives inside a temporary folder. It is removed when the script finishes.

```python
import json
import socket
import sys
from tempfile import TemporaryDirectory


def send_line(peer, message):
    wire = json.dumps(message) + "\n"
    peer.sendall(wire.encode("ascii"))


method = sys.argv[1]
with TemporaryDirectory(prefix="academy-rpc-", dir="/tmp") as folder:
    path = folder + "/queue.sock"
    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as listener:
        listener.settimeout(2)
        listener.bind(path)
        listener.listen()
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as client:
            client.settimeout(2)
            client.connect(path)
            server, _ = listener.accept()
            with server:
                server.settimeout(2)
                send_line(client, {"id": 7, "method": method})
                with server.makefile("r", encoding="ascii") as reader:
                    request = json.loads(reader.readline())
                if request["method"] == "ping":
                    reply = {"id": request["id"], "result": "pong"}
                else:
                    reply = {"id": request["id"], "error": "unknown method"}
                send_line(server, reply)
                with client.makefile("r", encoding="ascii") as reader:
                    reply = json.loads(reader.readline())
                print(reply["id"], reply.get("result", reply.get("error")))
```

AF_UNIX selects a local Unix domain socket. SOCK_STREAM gives both sides a byte stream.
sendall writes the whole small message or raises an error. The text reader waits for a newline.
The two-second timeouts bound any socket wait. Closing the sockets ends the connection.

```sh
python3 rpc.py ping
python3 rpc.py size
```

Expect these lines, one from each command.

```text
7 pong
7 unknown method
```

Change the request ID from 7 to 12. Run ping again. Expect `12 pong`.

- [ ] Run the success and error cases.
- [ ] Change the ID and see the new value in the reply.
- [ ] Point to where the sender adds the delimiter and where the receiver waits for it.
