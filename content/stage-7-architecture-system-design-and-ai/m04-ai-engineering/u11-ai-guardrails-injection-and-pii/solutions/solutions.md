# Solutions

## `redact_pii`

Using `re.subn` performs replacement and counts matches in a single pass per pattern. Running email,
SSN, and phone redactions in order prevents partial overlap and returns structured audit counts
without retaining raw sensitive values.

## `detect_prompt_injection`

Checking each named regex with `re.IGNORECASE` catches capitalization tricks while returning a
deterministic sorted list of triggered rule names. Runtime is O(r * n) for r rules and text
length n.

## `wrap_untrusted_context`

Escaping `<` and `>` inside retrieved text guarantees that no embedded `</untrusted_doc>` tag can
close the data container early, and stripping `"` from `doc_id` prevents attribute injection.

## Next practice

- Add reversible per-session token maps (`[EMAIL_1]`) so downstream tools can rehydrate safely
- Extend `redact_pii` to detect API key prefixes such as `sk-...` or `ghp_...`
- Pair `detect_prompt_injection` with a unit test suite of indirect injection fixtures
