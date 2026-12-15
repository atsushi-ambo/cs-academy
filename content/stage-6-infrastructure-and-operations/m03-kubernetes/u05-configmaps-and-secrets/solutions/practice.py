def decode_secret_data(encoded):
    import base64

    return {k: base64.b64decode(v).decode("utf-8") for k, v in encoded.items()}


def merge_env_sources(configmap, secret_decoded, overrides):
    return {**configmap, **secret_decoded, **overrides}


def redact_env(env, secret_keys):
    secret_set = set(secret_keys)
    return {k: ("[REDACTED]" if k in secret_set else v) for k, v in env.items()}
