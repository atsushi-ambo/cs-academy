# JavaScript in the browser

## Why

A status page should react to a click and show fresh data. A short wait is normal, so show it.

## Picture

```text
click --> handler --> Loading --> fetch response --> new text
                                        |
                                        +--> error label
```

The handler writes Loading when the user clicks. It updates the label again after the request ends.

## Example

In the model, keys name elements. The same label can change twice.

```python
labels = {"status": "Idle"}
labels["status"] = "Loading"
print(labels["status"])
code = 404
labels["status"] = "HTTP " + str(code)
print(labels["status"])
```

```text
Loading
HTTP 404
```

## Common mistakes

Register the handler without calling it. A fetch response can have status 404, so check response.ok first.
Use textContent for plain text. innerHTML would run HTML from user text, which opens the door to XSS. textContent shows it as text. Check for a missing element before using it.

## At work

Dashboards use click handlers to refresh one panel. A network error and an HTTP error explain different events.
With more than one request in flight, apps may need to ignore old replies. This lab uses one refresh at a time.

## Summary

Find the element, wait for the event, then show the loading and result states.
