# Solutions

## `latest_adr`

Track visited ADR IDs in a `set`. Follow `superseded_by` pointers until reaching `None`, raising `ValueError("cycle")` if any ID repeats.

## `validate_adr`

Check four independent rules: required non-empty fields, membership in the four valid statuses, presence of `superseded_by` when `status == "Superseded"`, and absence of `superseded_by` otherwise. Return the sorted error codes.

## `active_adr_index`

Filter for `"Accepted"` records, sort by numeric `"id"`, and format each entry with 4-digit zero-padding (`:04d`).
