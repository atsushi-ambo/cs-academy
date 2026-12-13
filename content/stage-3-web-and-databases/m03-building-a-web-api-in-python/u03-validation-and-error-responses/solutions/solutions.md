# Solutions: Validation and error responses

## `validate_user_payload`

Collecting all field errors into a single dictionary lets clients fix every problem in one round trip instead of discovering them one by one. Explicitly excluding `bool` prevents `True` from passing an `isinstance(age, int)` check.

## `error_response`

Wrapping `code`, `message`, and optional `fields` inside `{"error": ...}` produces a uniform error envelope across all endpoints and omits `"fields"` when none are present.

## `parse_and_validate_json`

Separating JSON decoding (400 Bad Request) from schema validation (422 Unprocessable Entity) gives clients accurate status codes and prevents non-dict JSON values (like `[]` or `123`) from crashing field lookups.
