# Hands-on · inspect a tool call with jq

This is optional. Use a terminal with `jq` installed. These values are made up.
Use a new scratch folder if you want to save the JSON.

```sh
printf '%s\n' '{"tool_calls":[{"function":{"name":"lookup_room"}}]}' |
  jq -r '.tool_calls[0].function.name'
```

Expect `lookup_room` without quotes. Remove `-r` and compare. The output becomes `"lookup_room"`.

If you already have a local Ollama server and a tool-capable local model, try the real request below.
Replace `YOUR_LOCAL_MODEL` with a name shown by `ollama ls`. Use the loopback address for this demo.
The server replies in JSON. The filter prints just the list of requested calls.

```sh
curl -fsS --max-time 60 http://127.0.0.1:11434/api/chat \
  -H 'Content-Type: application/json' \
  -d '{
    "model": "YOUR_LOCAL_MODEL",
    "stream": false,
    "messages": [{"role": "user", "content": "Use lookup_room to check whether maps is open."}],
    "tools": [{
      "type": "function",
      "function": {
        "name": "lookup_room",
        "description": "Read the opening status of one museum room.",
        "parameters": {
          "type": "object",
          "properties": {"room": {"type": "string"}},
          "required": ["room"]
        }
      }
    }]
  }' | jq '.message.tool_calls'
```

Look for a request named `lookup_room` with an argument `room` of `maps`. The model may return `null`.
The function definition gives the model a description. Only the app could perform the actual room lookup.
Read the name and argument yourself. Use the toy room list in the lesson to check the expected result.
Ollama can return several calls in one reply. Its tool result messages use `tool_name`.
In an app, check the reply fields and send results back in the order and format the API expects.

- [ ] Compare the two jq outputs from the fixed JSON.
- [ ] If you tried Ollama, record whether the model asked for the expected tool.
- [ ] Save the synthetic JSON as evidence if you keep a learning log.
