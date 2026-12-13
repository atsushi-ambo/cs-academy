# Solutions

## `decode_secret_data`

Decode each base64 value to UTF-8 text into a new dictionary so the input mapping is never mutated. Time and space are O(n) in total byte length.

## `merge_env_sources`

Dictionary unpacking `{**configmap, **secret_decoded, **overrides}` creates a fresh dictionary with later sources taking precedence. Time and space are O(k) for k total keys.

## `redact_env`

Convert `secret_keys` to a set for O(1) membership checks and return a new dictionary with masked values for secret keys. Time and space are O(n + m).
