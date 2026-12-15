# Answers for Installing Python 3.13 with uv

## `meets_min_version`

Split both version strings on `"."` and convert each part to `int`. Pad the shorter list with `0` so `"3.13"` and `"3.13.0"` compare identically, then compare tuples.

Next practice

- Parse a version string that starts with `"Python "`

## `select_python`

Filter `installed_versions` using exact match or `requested_prefix + "."` so `"3.1"` does not accidentally match `"3.13.0"`. Then use `max()` with a key function that converts each version to a tuple of integers.

Next practice

- Return all matching versions sorted from newest to oldest
