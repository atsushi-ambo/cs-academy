# At home: time sequential vs concurrent asyncio tasks

Run this Python script in your terminal:

```sh
python3 -c '
import asyncio, time

async def io_wait(n):
    await asyncio.sleep(0.1)
    return n

async def main():
    t0 = time.perf_counter()
    for i in range(3):
        await io_wait(i)
    seq = time.perf_counter() - t0

    t1 = time.perf_counter()
    await asyncio.gather(*(io_wait(i) for i in range(3)))
    conc = time.perf_counter() - t1
    print(f"sequential={seq:.2f}s concurrent={conc:.2f}s")

asyncio.run(main())
'
```

- [ ] Observe `sequential` around `0.30s` and `concurrent` around `0.10s`.
- [ ] Explain why `gather` finishes in roughly `max(delays)` instead of `sum(delays)`.
- [ ] Replace `await asyncio.sleep(0.1)` with `time.sleep(0.1)` and verify why `concurrent` jumps back to `0.30s`.
