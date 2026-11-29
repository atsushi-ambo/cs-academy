# Exceptions: raise, try, except

## Why

A service should report invalid settings clearly. It should also let coding errors reach the caller.

## Follow the path

```text
try completes normally -> else    -> finally
matching error         -> except  -> finally
unmatched error         -----------> finally -> caller
```

Only normal completion in try reaches else. Each path shown runs finally.

## Example

```python
try:
    count = int("12")
except ValueError:
    print("bad count")
else:
    print(count)
finally:
    print("finished")

```

This prints `12` and then `finished`.

## Common mistakes

A wide try block can mistake a saving error for a conversion error.
Keep just the conversion inside try. Do cleanup in finally even when no handler is needed.

## At work

Catch a timeout during a read from a service. Try again up to a fixed limit.
Let the last timeout or any other error reach the caller.

## Summary

Raise a clear type and message. Catch only expected errors.
Use else for success work and finally for cleanup.

## Model answer

A slow connection may work on the next attempt, so I catch TimeoutError. I return as soon as a call works. I re-raise the last timeout when the limit is reached. Any other error reaches the caller at once.
