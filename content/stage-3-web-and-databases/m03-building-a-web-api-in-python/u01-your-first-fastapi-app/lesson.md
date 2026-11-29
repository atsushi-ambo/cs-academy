# Your first FastAPI app

A library screen needs fresh room hours. It can ask an API each time a visitor picks a day.

## Request flow

```text
client -- GET /hours?day=sat --> route --> hours("sat")
client <-- 200 + JSON ---------- response
```

The server picks the handler using GET and /hours. It passes sat as a query value.
It turns the handler's result into JSON and sends it back.

## Example

```python
import json

def hours(query):
    day = query.get("day", "mon")
    return {"day": day, "open": day != "sun"}

target = "/hours?day=sat"
path = target.split("?", 1)[0]
routes = {("GET", "/hours"): hours}
print(json.dumps(routes[("GET", path)]({"day": "sat"})))
```

The line is {"day": "sat", "open": true}.

## Common mistakes

Register the function without calling it. Use the path alone for route matching.
Use a JSON serializer so booleans and empty values use JSON syntax.

## Real-world use

A monitor can call a health route to see if the server answers. A server can also send HTML it builds on demand.
In that case the response body is a page the browser can draw. The room hours API sends data as JSON instead.

## Summary

Method and path select a handler. Query options guide the handler. Status and body tell the client what happened.
