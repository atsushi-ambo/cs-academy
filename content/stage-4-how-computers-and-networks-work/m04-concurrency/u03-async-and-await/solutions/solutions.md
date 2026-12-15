# Practice solutions

## `async_square_all`

Define an `async def square(n)` coroutine that yields with `await asyncio.sleep(0)` and returns `n * n`, then schedule all items concurrently with `asyncio.gather` inside `asyncio.run`.

## `run_bounded`

Guard each worker's body with `async with asyncio.Semaphore(limit):`, updating `active` and `peak` around `await asyncio.sleep(0)`, and return `(results, peak)` from `asyncio.run`.
