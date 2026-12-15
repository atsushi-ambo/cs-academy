# Validation and error responses

## Why

An API cannot trust data sent over the network. Validating inputs at the boundary stops bad data from reaching your database, and returning consistent JSON errors helps clients fix mistakes quickly without guessing.

## Choosing the right 4xx status code

- **400 Bad Request**: The request syntax is broken (for example, malformed JSON or a JSON array where an object is required).
- **422 Unprocessable Entity**: The JSON parsed cleanly, but field values failed validation (missing `name`, negative `age`, invalid email).
- **404 Not Found**: The requested resource ID does not exist.
- **409 Conflict**: The request conflicts with current state (for example, duplicate email on signup).

## A subtle Python trap: `bool` is a subclass of `int`

In Python, `isinstance(True, int)` is `True`! Always check `isinstance(v, int) and not isinstance(v, bool)` when validating integer JSON fields.

## Consistent error envelopes

Return a predictable JSON shape on every error:

```json
{
  "error": {
    "code": "validation_error",
    "message": "Invalid input",
    "fields": {
      "age": "must be an integer between 0 and 150"
    }
  }
}
```

For unexpected **500 Internal Server Error** failures, log the full traceback on the server, but return only a generic message to the client so internal paths, SQL queries, or secrets are never leaked.
