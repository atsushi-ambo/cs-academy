# At home: create and remove a ticket

In a scratch folder with Python 3.10 or later, run python3 -m venv .venv.
Run .venv/bin/python -m pip install "fastapi[standard]".
Save this as tickets_api.py. The app stores practice tickets in memory.

```python
from fastapi import FastAPI, Response

app = FastAPI()
tickets = {}

@app.post("/tickets", status_code=201)
def create(title: str, response: Response):
    ticket_id = max(tickets, default=0) + 1
    tickets[ticket_id] = title
    response.headers["Location"] = f"/tickets/{ticket_id}"
    return {"id": ticket_id, "title": title}

@app.delete("/tickets/{ticket_id}")
def remove(ticket_id: int):
    if ticket_id not in tickets:
        return Response(status_code=404)
    del tickets[ticket_id]
    return Response(status_code=204)
```

To keep curl short, this lab sends the title in the query string. A real API sends data like this as a JSON body.
A call without title gets status 422 from FastAPI. The DELETE answers have an empty body here, while our Python model returns a JSON error.
This demo can reuse a removed ID. Real services should use a durable ID source.
The braces in the route capture the ID. FastAPI converts it to an int.
The Response object can carry headers or send only a status.

```sh
.venv/bin/python -m uvicorn tickets_api:app --host 127.0.0.1 --port 8000
```

From a second terminal, run these commands once, starting with an empty app.

```sh
curl -sS -i -X POST 'http://127.0.0.1:8000/tickets?title=Door'
curl -sS -X DELETE -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8000/tickets/1
curl -sS -X DELETE -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8000/tickets/1
```

Look for status 201 and location: /tickets/1 first. The next commands print 204 and 404.
Change the DELETE path to /tickets/8 to see a miss before any deletion. Stop the server with Ctrl-C.
Save the three statuses and the URL as your practice record.
