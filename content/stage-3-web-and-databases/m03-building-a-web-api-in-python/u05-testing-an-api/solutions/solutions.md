# Solutions: Testing an API

## `make_test_app`

Creating `items = {}` and `next_id = [1]` inside `make_test_app()` guarantees every test gets a fresh, isolated store with zero cross-test leakage. Returning copies (`dict(item)`) prevents callers from mutating internal state by accident.

## `run_crud_contract`

Verifying the full lifecycle (`POST` -> 201, `GET` -> 200, `DELETE` -> 204, follow-up `GET` -> 404) checks both status codes and actual state transitions.

## `handle_weather_endpoint`

Validating `city` before calling `fetcher` avoids wasted upstream requests (422), and catching upstream exceptions maps external failures to `502 Bad Gateway` cleanly so both paths can be tested with simple fake functions.
