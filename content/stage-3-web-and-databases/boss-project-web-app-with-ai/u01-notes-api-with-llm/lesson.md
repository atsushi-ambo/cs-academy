# Project: Build a notes API + page that summarizes notes with an LLM API

## Why

This Stage 3 boss project brings together every layer of a real web application:

1. **HTTP & validation**: Validate incoming JSON (`title`, `body`) and return clear `422`, `201`, `200`, or `502` responses.
2. **Database persistence**: Store notes in SQL with parameterized queries so user text can never cause SQL injection.
3. **LLM integration**: Call an injected **LLM client** to summarize each note, degrading gracefully if the upstream model times out (`502` while keeping the saved note intact).
4. **Safe HTML page**: Render a clean HTML page displaying each note and its summary, escaping every user-controlled string with `html.escape(..., quote=True)` for **XSS prevention**.
5. **Secrets & testing**: Keep real LLM **API keys** in environment variables (`os.environ["LLM_API_KEY"]`), never in HTML or Git, and test the entire stack offline with a **mock client**.

## Architecture

```text
Browser / curl
  |-- POST /notes (JSON) --> validate --> SQLite INSERT --> llm_client(title, body) --> SQLite UPDATE summary --> 201 JSON
  |-- GET / (HTML)       --> SQLite SELECT --> html.escape every field --> 200 HTML page
```

## Security checklist

- Never interpolate `title`, `body`, or `summary` into SQL—always use `?` (or `%s` in PostgreSQL).
- Never interpolate raw `title`, `body`, or `summary` into HTML—always wrap in `html.escape(..., quote=True)`.
- Never include `LLM_API_KEY` or raw exception tracebacks in API error responses.
