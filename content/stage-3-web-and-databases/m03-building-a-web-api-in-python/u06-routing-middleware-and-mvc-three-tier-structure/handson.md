# At home: trace a server request

In a scratch folder with Python 3.10 or later, run python3 -m venv .venv.
Run .venv/bin/python -m pip install "fastapi[standard]".
Save the file as servers_api.py.

```python
from fastapi import FastAPI

app = FastAPI()

@app.middleware("http")
async def tag(request, call_next):
    response = await call_next(request)
    response.headers["x-lab-trace"] = "seen"
    return response

@app.get("/servers/latest")
def latest():
    return {"special": True}

@app.get("/servers/{name}")
def server(name: str):
    return {"name": name}
```

The middleware uses await to wait for the next response. The app then adds the header.

```sh
.venv/bin/python -m uvicorn servers_api:app --host 127.0.0.1 --port 8000
```

In a second terminal, ask for a server and for the fixed path.

```sh
curl -sS -i http://127.0.0.1:8000/servers/web-7
curl -sS -i http://127.0.0.1:8000/servers/latest
```

Both responses contain x-lab-trace: seen. The bodies are {"name":"web-7"} and {"special":true}.
Stop the server and move the whole /servers/latest function and decorator below /servers/{name}.
Restart and ask for /servers/latest. Now expect {"name":"latest"} with the same header.
Stop the server with Ctrl-C. Record the two bodies for /servers/latest and explain what changed.
