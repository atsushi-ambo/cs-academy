def chunk_bytes(data, chunk_size):
    import hashlib

    if not isinstance(data, bytes) or type(chunk_size) is not int or chunk_size <= 0:
        raise ValueError("data must be bytes and chunk_size must be a positive int")
    chunks = []
    for i in range(0, len(data), chunk_size):
        piece = data[i : i + chunk_size]
        digest = hashlib.sha256(piece).hexdigest()
        chunks.append((digest, piece))
    return chunks


def compute_delta_blocks(local_hashes, remote_hashes):
    remote_set = set(remote_hashes)
    seen = set()
    missing = []
    for h in local_hashes:
        if h not in remote_set and h not in seen:
            seen.add(h)
            missing.append(h)
    return missing


def detect_sync_conflict(base_version, client_version, server_version):
    for v in (base_version, client_version, server_version):
        if type(v) is not int or v < 0:
            raise ValueError("versions must be non-negative ints")
    if client_version < base_version or server_version < base_version:
        raise ValueError("client and server versions must be >= base_version")
    client_changed = client_version > base_version
    server_changed = server_version > base_version
    if not client_changed and not server_changed:
        return "up_to_date"
    if not client_changed and server_changed:
        return "fast_forward"
    if client_changed and not server_changed:
        return "upload"
    return "conflict"
