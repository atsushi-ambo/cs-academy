# Docker Compose: app + database

## Why
Running an API and a database with separate `docker run` commands quickly becomes fragile. `compose.yaml` declares the whole stack—services, networks, volumes, and healthchecks—in one version-controlled file.

## Example `compose.yaml`

```yaml
services:
  db:
    image: postgres:16-alpine
    environment:
      POSTGRES_USER: app
      POSTGRES_PASSWORD: secret
      POSTGRES_DB: notes
    volumes:
      - pgdata:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U app -d notes"]
      interval: 5s
      timeout: 3s
      retries: 5

  api:
    build: .
    ports:
      - "127.0.0.1:8000:8000"
    environment:
      DATABASE_URL: postgresql://app:secret@db:5432/notes
    depends_on:
      db:
        condition: service_healthy

volumes:
  pgdata:
```

## Key ideas
- **Service DNS**: containers on the same Compose network resolve each other by service name (`db:5432`), never `localhost`.
- **Healthchecks + `depends_on`**: waits until Postgres accepts connections before starting `api`.
- **Named volumes**: `pgdata` survives `docker compose down` (only `docker compose down -v` deletes it).
- **Port bindings**: `"127.0.0.1:8000:8000"` exposes the API only to your local machine.

## Summary
Use Compose service names for container-to-container URLs, healthchecks for startup readiness, and named volumes for database state.
