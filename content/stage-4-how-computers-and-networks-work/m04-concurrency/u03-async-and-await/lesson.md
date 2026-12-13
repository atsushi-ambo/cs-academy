# async and await in Python

## Why

Network servers, web scrapers, and API gateways spend most of their time waiting on sockets. Python's `asyncio` lets a single thread handle thousands of concurrent I/O waits without thread-stack overhead or preemptive data races.

## Diagram

```text
Event Loop (1 thread)
  |-- runs Task A --> hits `await` (yields)
  |-- runs Task B --> hits `await` (yields)
  |-- resumes Task A --> finishes
  |-- resumes Task B --> finishes
```

## Example

```python
import asyncio

async def fetch(name, delay):
    await asyncio.sleep(delay)
    return f"{name}:ok"

async def main():
    results = await asyncio.gather(fetch("db", 0.1), fetch("api", 0.1))
    print(results)

asyncio.run(main())
```

## Common mistakes

- Calling an `async def` function without `await` (creates an unawaited coroutine object).
- Calling blocking `time.sleep()` or synchronous `requests.get()` inside a coroutine, stalling the whole event loop.
- Launching unbounded `gather()` calls instead of capping concurrency with `asyncio.Semaphore`.

## Real-world use

FastAPI, `aiohttp`, and async database drivers use `asyncio` to serve thousands of concurrent requests per worker process.

## Summary

`async`/`await` provides single-threaded cooperative concurrency: yield at `await`, overlap waits with `asyncio.gather`, cap concurrency with `asyncio.Semaphore`, and never block the event loop.
