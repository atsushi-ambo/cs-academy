# Build and test a Python Dockerfile

These optional commands require Docker locally (not graded).

## 1. Build the image

In a directory containing your `Dockerfile`, `requirements.txt`, `.dockerignore`, and `app.py`:

```sh
docker build -t notes-api:dev .
```

## 2. Test layer caching

Edit a comment in `app.py` and rebuild:

```sh
docker build -t notes-api:dev .
```

Confirm that `RUN pip install ...` shows `CACHED` in the build output.

## 3. Run and verify

```sh
docker run --rm -p 8000:8000 notes-api:dev
```

In another terminal, test `curl -i http://127.0.0.1:8000/health` and stop the container with `Ctrl+C` to confirm a fast shutdown.
