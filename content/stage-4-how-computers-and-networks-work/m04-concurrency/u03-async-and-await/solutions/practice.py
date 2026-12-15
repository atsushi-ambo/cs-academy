def async_square_all(nums):
    import asyncio

    async def square(n):
        await asyncio.sleep(0)
        return n * n

    async def runner():
        return list(await asyncio.gather(*(square(n) for n in nums)))

    return asyncio.run(runner())


def run_bounded(items, limit):
    import asyncio

    async def runner():
        sem = asyncio.Semaphore(limit)
        active = 0
        peak = 0

        async def worker(val):
            nonlocal active, peak
            async with sem:
                active += 1
                peak = max(peak, active)
                await asyncio.sleep(0)
                active -= 1
                return val * 2

        results = list(await asyncio.gather(*(worker(x) for x in items)))
        return results, peak

    return asyncio.run(runner())
