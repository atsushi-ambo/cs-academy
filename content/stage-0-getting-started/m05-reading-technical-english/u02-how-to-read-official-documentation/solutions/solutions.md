# Answers for How to read official documentation

## `parse_signature`

Split on `"("` to separate the function name from the parameter list, then strip the closing `")"`. When the parameter string is non-empty, split on `","` and classify each parameter by whether `"="` appears in it.

Next practice

- Also record each optional parameter's default value in a dictionary

## `feature_status`

Convert version strings to `(major, minor)` integer tuples so `"3.13" > "3.9"`. Check `current < added` first, then `deprecated is not None and current >= deprecated`, and otherwise return `"available"`.

Next practice

- Handle a `removed` version and return `"removed"` when `current >= removed`
