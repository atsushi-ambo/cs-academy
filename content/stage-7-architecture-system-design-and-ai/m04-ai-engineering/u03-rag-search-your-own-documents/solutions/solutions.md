# Solutions

## `chunk_text`

Validating `chunk_size > 0` and `0 <= overlap < chunk_size` guarantees every loop iteration advances
`start` by at least 1 character. Stopping as soon as `start + chunk_size >= len(text)` avoids
emitting redundant trailing fragments already covered by the last chunk. Time is proportional to the
total emitted characters.

## `cosine_similarity`

Checking equal non-zero lengths avoids silent truncation from `zip`. Returning `0.0` when either
vector has zero norm prevents `ZeroDivisionError`. For d-dimensional vectors, the dot product and
norms run in O(d) time and O(1) extra space.

## `retrieve_top_k`

Each document is scored once against `query_vec` and filtered against `min_score` before sorting by
`(-score, id)`. Building fresh result dictionaries keeps the caller's `docs` list untouched. For n
documents of dimension d, scoring and sorting take O(n * d + n log n) time.

## `build_grounded_prompt`

Returning the abstention string immediately when `matches` is empty prevents ungrounded answers.
Formatting each chunk as `[id] text` gives the model stable identifiers to cite. Joining all lines
once runs in O(m) time for m total characters.

## Next practice

- Split chunks on word boundaries instead of raw character offsets
- Add metadata filters (such as document date or department) before vector scoring
- Check whether every bracketed citation in a model reply exists in `matches`
