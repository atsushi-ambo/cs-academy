# Object-oriented design and SOLID

## Why
When alerts gain new formats, the sending code should still be easy to check.

## Diagram
```text
caller -> service -> formatter.format(message)
                   -> sink.write(text)
```
The service asks the formatter for text first. It passes the returned text to the sink.

## Example
```python
class PrefixFormatter:
    def format(self, message):
        return "ops: " + message

print(PrefixFormatter().format("db"))
```
This prints `ops: db`. The caller keeps the same format method call for other formats.

## Common mistakes
Two objects can share method names and still return different types. Check the full contract.
A sender that creates its own output cannot readily swap in a recorder for a test.

## Real-world use
Keep the rules for an alert separate from the text and the place it goes. Test with an in-memory sink.

## Summary
SRP separates reasons to change. OCP lets behavior grow at a stable boundary.
LSP protects the contract. ISP keeps the interface small. DIP keeps policy tied to a contract shared with details.
