# Agents and tool use

## Why this matters

The museum desk has today's opening times. A model can use the desk data to give a useful reply.

## One round in the toy protocol

```text
visitor question -> model -> tool request -> app checks -> room lookup
                       ^                                      |
                       +-------- observation with ID ---------+
```

The model asks to run a tool. The app checks the name and argument, then looks up the room.
The toy app puts the observation right after its call in history.
Both messages carry the same ID. A later model reply can use that result.

## Example

```python
rooms = {"maps": "open"}
call = {"kind": "call", "id": "m8", "name": "lookup_room", "room": "maps"}
if call["name"] == "lookup_room":
    result = rooms.get(call["room"], "unknown room")
    observation = {"kind": "observation", "id": call["id"], "text": result}
    print(observation["id"], observation["text"])
```

This prints `m8 open`. This small example has a fixed request with a known string argument.

## Common mistakes

- A tool call only asks for work. The app checks and runs the tool.
- In the toy protocol, copy the call ID even when two requests ask about the same room.
- A tool call can be followed by another call. Set a limit on model requests.

## At work

A support agent can use a read-only catalog or a known status source.
Test the loop with a fake model first. Test that calls outside the allowlist stop before any action.
Check the shape of real API replies before dispatching a tool.
Use the provider's rules to send each result back with its matching call.

## Summary

Check the request, run the permitted tool, link its result, and stop within the limit.

### Model answer

The model asks for a lookup. The app checks the name and the room before it runs the tool.
In this toy protocol, the app puts the result after the call and copies its ID.
The loop stops when the model answers or reaches its round limit.
