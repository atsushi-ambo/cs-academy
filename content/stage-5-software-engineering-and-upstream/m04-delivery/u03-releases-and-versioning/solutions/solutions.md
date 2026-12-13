# Solutions

## `sort_versions`

Use `sorted()` with a key function that strips an optional leading `"v"`, splits on `"."`, and converts each segment to an `int` tuple so numeric order is used without modifying the input strings.

## `next_version`

Scan all commits once to detect breaking (`!` in prefix or `"BREAKING CHANGE"` in message), `feat`, and `fix` entries. Apply the highest-priority bump (`major > minor > patch`) and reset lower components to `0`.

## `build_changelog`

Partition each commit on the first `":"`. Route prefixes ending in `"!"` exclusively to `"breaking"`, `"feat"` to `"features"`, and `"fix"` to `"fixes"`, stripping whitespace from each description.
