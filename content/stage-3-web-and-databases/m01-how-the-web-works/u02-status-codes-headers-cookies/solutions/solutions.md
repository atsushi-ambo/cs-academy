# Solutions: Status codes, headers, cookies

## `status_class`

Grouping by hundreds (`200..299`, `300..399`, `400..499`, `500..599`) maps any standard HTTP response code to its class in O(1) time.

## `parse_cookie_header`

Splitting on `;` and then once on `=` preserves any `=` characters inside cookie values (such as base64 tokens). Ignoring empty or malformed segments keeps the parser resilient in O(n) time.

## `build_set_cookie`

Collecting the `name=value` pair and enabled attributes into a list and joining with `"; "` guarantees consistent semicolon formatting without trailing delimiters.
