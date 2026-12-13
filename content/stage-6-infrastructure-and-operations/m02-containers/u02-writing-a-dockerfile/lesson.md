# Writing a Dockerfile for your Stage 3 app

## Why
A Dockerfile turns your local Python web app into a repeatable, portable image that runs identically on your laptop, CI, and production servers.

## A solid Python API Dockerfile

```dockerfile
FROM python:3.13-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
```

## Key habits
1. **Pin base images**: use `python:3.13-slim`, never `python:latest`.
2. **Order for layer caching**: put files that change rarely (`requirements.txt`) before files that change constantly (app code).
3. **Use `.dockerignore`**: exclude `.git`, `.venv`, `__pycache__`, and `.env` from the build context.
4. **Use exec-form `CMD`**: `["uvicorn", ...]` runs your app as PID 1 so `SIGTERM` triggers a graceful shutdown.
5. **Bind `0.0.0.0`**: binding `127.0.0.1` inside a container prevents published ports (`-p 8000:8000`) from reaching your server.

## Summary
Good Dockerfiles are short, deterministic, cache-friendly, and handle shutdown signals cleanly.
