# Run a multi-container stack with Docker Compose

These optional commands require Docker Compose locally (not graded).

## 1. Start the stack

```sh
docker compose up -d --build
docker compose ps
```

Confirm `db` shows `(healthy)` and `api` is `Up`.

## 2. Verify logs and connectivity

```sh
docker compose logs -f --tail=30 api
```

## 3. Test volume persistence

```sh
docker compose down
docker compose up -d
```

Confirm data written to Postgres before `down` is still present after `up` (because we did not pass `-v`).
