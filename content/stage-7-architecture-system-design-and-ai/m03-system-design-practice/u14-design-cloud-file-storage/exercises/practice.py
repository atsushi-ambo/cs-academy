def chunk_bytes(data, chunk_size):
    raise NotImplementedError


def compute_delta_blocks(local_hashes, remote_hashes):
    raise NotImplementedError


def detect_sync_conflict(base_version, client_version, server_version):
    raise NotImplementedError
