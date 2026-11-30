def transfer_paths(action, local_dir, remote_dir, name):
    local_path = local_dir.rstrip("/") + "/" + name
    remote_path = remote_dir.rstrip("/") + "/" + name
    if action == "put":
        return local_path, remote_path
    return remote_path, local_path


def matches_digest(data, expected):
    from hashlib import sha256

    return sha256(data).hexdigest() == expected


def publish_status(stage_exists, digest_ok, final_exists):
    if not stage_exists:
        return "missing copy"
    if not digest_ok:
        return "bad digest"
    if final_exists:
        return "name taken"
    return "ready"
