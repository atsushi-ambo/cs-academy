# JSON, storage, and single-page apps

## Why

A dashboard needs to keep a user's pins through reloads. It can also switch views without loading a new document.

## Picture

```text
live pins -- serialize --> saved text -- parse --> restored pins
```

The first arrow writes JSON text. The second arrow reads the text back into values.

```text
URL -- router --> view
```

When Back restores the URL, the router can show the correct view again.

## Example

```python
import json

storage = {}
storage["pins"] = json.dumps(["web"])
print(json.loads(storage["pins"]))
routes = {"/notes": "Notes"}
print(routes.get("/notes", "Not found"))
```

```text
['web']
Notes
```

## Common mistakes

Check both JSON syntax and the type of the parsed value. Text can be valid JSON and still have the wrong shape.
Changing the history does not update the view by itself. Handle Back as well as link clicks.
A reload on /notes asks the server for /notes. The server must send the same page for every route, or the user sees 404.

## At work

A status board can save a small view preference in localStorage. sessionStorage lasts within a tab's page session.
Keep important shared data on the server. Browser storage is small and can be cleared.

## Summary

Save text, restore and check values, and render the view for the current URL.
