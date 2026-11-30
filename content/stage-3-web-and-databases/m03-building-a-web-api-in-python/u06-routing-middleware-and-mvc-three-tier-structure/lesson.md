# Routing, middleware, and layers

Server details and health pages all need routing. They may also need the same request log.

## The request path through the app

```text
request -> middleware -> router -> controller -> service -> data access
response <- middleware <- view <---- decision <------------- saved state
```

Middleware runs around the web work. The controller selects the service call.
The service checks a rule with saved data. The view shapes the result for the client.

## Example

```python
def restart_decision(load_state, name):
    state = load_state(name)
    if state is None:
        return "missing"
    if state == "down":
        return "allowed"
    return "blocked"

states = {"web-7": "down"}
print(restart_decision(states.get, "web-7"))
```

The line is allowed. A dictionary's get method can act as a lookup function.

## Common mistakes

Match fixed segments as well as captures. Order a fixed route before a template that also matches it.
Return the next response from middleware. Put service rules outside the code that writes an HTTP status.

## Real-world use

A request ID is a label that helps you find related log entries. Middleware can attach one for all endpoints.
Teams often keep the service layer independent so a CLI and a web app can use the same rule.

## Summary

The router picks a handler. Middleware wraps it. Keep presentation, rules, and storage concerns clear.
