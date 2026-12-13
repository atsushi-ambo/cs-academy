# Solutions

## `audit_image_security`

Track the final `USER` instruction (defaulting to `"root"`), inspect `ENV`/`ARG` variable names for secret keywords, and check every `FROM` reference for missing tags/digests or `:latest`.

## `estimate_image_size`

In a multi-stage build, earlier stages are discarded; summing only `stages[-1]["layers"]` gives the final runtime image size.

## `filter_blocking_cves`

Normalize severity strings to uppercase for case-insensitive matching, optionally require a truthy `fixed_version`, and return sorted unique CVE IDs.
