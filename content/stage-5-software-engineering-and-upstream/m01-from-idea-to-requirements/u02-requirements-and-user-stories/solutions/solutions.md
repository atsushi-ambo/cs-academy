# Solutions

## `find_vague_words`

Convert `vague_words` into a lowercase set for O(1) membership checks. Split the text on whitespace, strip punctuation, lowercase each token, and collect matches in a set before returning a sorted list.

## `valid_acceptance_criteria`

Reject an empty list immediately. For each criterion, lowercase the text and use `str.find` to verify that `"given"`, `"when"`, and `"then"` all appear and satisfy `0 <= g < w < t`.

## `ready_stories`

Check each story in order: verify `role`, `goal`, and `benefit` are non-empty, confirm `criteria` is non-empty and every entry has ordered Given-When-Then clauses, and ensure no vague word appears in the goal or any criterion.
