def transfer_paths(action, local_dir, remote_dir, name):
    raise NotImplementedError


def matches_digest(data, expected):
    raise NotImplementedError


def publish_status(stage_exists, digest_ok, final_exists):
    raise NotImplementedError
