# Solutions: Connecting to PostgreSQL safely (parameters)

## `find_user_by_email`

Passing `(email,)` as a single-element tuple binds the email string strictly as a data value, neutralizing SQL injection payloads such as `' OR '1'='1`.

## `list_products_sorted`

SQL parameters cannot bind column names or `ASC`/`DESC` keywords. Mapping `sort_by` and `direction` through strict allowlist dictionaries guarantees only vetted SQL fragments ever reach the query string.

## `find_users_by_ids`

Returning `[]` immediately avoids invalid `IN ()` syntax on an empty list. Generating `", ".join("?" for _ in ids)` creates the exact number of placeholders while still binding every ID value safely as a parameter.
