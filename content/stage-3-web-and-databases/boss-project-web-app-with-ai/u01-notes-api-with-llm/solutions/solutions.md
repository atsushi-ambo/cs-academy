# Solutions: Build a notes API + page that summarizes notes with an LLM API

## `init_notes_db`

Using `CREATE TABLE IF NOT EXISTS notes (...)` makes initialization idempotent so it can be called safely at startup or in every isolated test fixture.

## `create_and_summarize_note`

Validating `title` and `body` up front prevents wasted LLM calls on bad input (422). Persisting the note with parameterized `INSERT` before calling `llm_client` implements graceful degradation: if the LLM raises an error, the user's note is still safely stored and the API returns `502` with the saved `id`.

## `render_notes_page`

Escaping `title`, `body`, and `summary` with `html.escape(..., quote=True)` defends against stored XSS even if a note or LLM summary contains `<script>` or HTML tags, and falls back to `"No summary yet"` when `summary` is `None`.
