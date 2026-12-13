# Testing an API

## Why

Manually clicking buttons or running `curl` after every edit misses regressions. Automated API tests run in milliseconds, verify your HTTP status codes and JSON contracts, and catch bugs before users see them.

## Arrange-Act-Assert and test isolation

Every API test should follow **Arrange-Act-Assert** and start from a clean slate (**test isolation**):

1. **Arrange**: Create a fresh in-memory database or app instance (a **fixture**) so tests never share state.
2. **Act**: Call your **test client** (`POST /items`, `GET /items/1`, `DELETE /items/1`).
3. **Assert**: Check both the HTTP status code AND the response body.

Shared global lists or mutable default arguments (`def make_app(store=[])`) cause **flaky tests** that pass alone and fail when run in a different order.

## Dependency injection and fakes

If an endpoint calls an external weather or LLM API, calling the real network inside unit tests makes tests slow, expensive, and flaky. Instead, pass the external client in as a parameter (**dependency injection**):

```python
def handle_weather(city, fetcher):
    try:
        temp = fetcher(city)
    except Exception:
        return 502, {"error": "upstream unavailable"}
    return 200, {"city": city, "temp_c": temp}
```

In tests, pass a tiny **fake** (`lambda c: 22` or a function that raises `TimeoutError`) to test both `200` success and `502` upstream failure deterministically offline.

## Common mistakes

- Only asserting `status == 200` without verifying the response payload or side effects.
- Sharing a single database or module-level dict across test cases.
- Only testing the happy path and forgetting `404`, `422`, and `502` error paths.
