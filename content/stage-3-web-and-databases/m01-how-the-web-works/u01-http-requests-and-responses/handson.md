# Optional home lab: curl

Use a terminal with Python 3 and curl. Start a server in a new temporary folder with one sample file.

```sh
lab=$(mktemp -d)
printf 'ready\n' > "$lab/status.txt"
python3 -m http.server 8000 --bind 127.0.0.1 --directory "$lab"
```

Leave that server running. In a second terminal run these commands.

```sh
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8000/status.txt
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8000/missing.txt
```

You should see 200, then 404. Try this variation and look for ready after the response headers.

```sh
curl -i http://127.0.0.1:8000/status.txt
curl -I http://127.0.0.1:8000/status.txt
```

Both status lines end in 200 OK. This small Python server says HTTP/1.0, not HTTP/1.1, but the status line has the same shape. Only the first response includes the file text.
Server dates and version details can vary. Try a missing path with --fail and check the shell exit code.

```sh
curl -s --fail -o /dev/null http://127.0.0.1:8000/missing.txt
echo $?
```

Expect 22. Stop the server with Ctrl+C. Check that you can point to the status, a header, and the body.
If you keep a home lab log, record the status lines and your own explanation in a separate practice repository.
