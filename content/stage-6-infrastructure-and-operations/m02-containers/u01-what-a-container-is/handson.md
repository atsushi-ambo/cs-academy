# Inspect a container's namespaces and cgroups

These optional commands require Docker locally (not graded).

## 1. Run a container with a memory limit

```sh
docker run --rm --name demo-ns --memory 64m alpine:3.20 sh -c "ps aux; sleep 5"
```

Notice that `sh` is **PID 1** inside the container's PID namespace.

## 2. Inspect image layers

```sh
docker image history alpine:3.20
```

Each line represents an immutable read-only layer in the image.

## 3. Observe ephemeral storage

```sh
docker run --rm alpine:3.20 sh -c "echo hello > /tmp/note && cat /tmp/note"
docker run --rm alpine:3.20 sh -c "ls /tmp/note || echo gone"
```

The second container starts from a fresh writable layer, so `/tmp/note` is gone.

## Check your notes
- Explain why `ps aux` inside the container only shows 2–3 processes.
- Note what happens to files written outside a mounted volume when `--rm` runs.
