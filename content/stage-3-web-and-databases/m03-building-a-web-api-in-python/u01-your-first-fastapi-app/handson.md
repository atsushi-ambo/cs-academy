# At home: a room-hours API

Use a new scratch folder and Python 3.10 or later. Install FastAPI and the Uvicorn development server in a virtual environment.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install "fastapi[standard]"
```

Save this as room_api.py in the scratch folder. An annotation like day: str tells FastAPI to read a string.

```python
from fastapi import FastAPI

app = FastAPI()

@app.get("/health")
def health():
    return {"state": "open"}

@app.get("/hours")
def hours(day: str = "mon"):
    return {"day": day, "open": day != "sun"}
```

```sh
.venv/bin/python -m uvicorn room_api:app --host 127.0.0.1 --port 8000
```

In a second terminal, run these commands. The quoted URL keeps ? in the URL.
curl prints the body by default. -o discards it here, and -w chooses a status field to print.

```sh
curl -sS -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8000/health
curl -sS 'http://127.0.0.1:8000/hours?day=sun'
```

Expect 200 on the first request and {"day":"sun","open":false} on the second.
Try /hour instead of /hours and inspect the status with the first command's flags. Expect 404.
Open http://127.0.0.1:8000/docs to see and try both routes. Stop Uvicorn with Ctrl-C.

Check that you have seen a success body and a missing-route status. Save those two observations as your practice record.
