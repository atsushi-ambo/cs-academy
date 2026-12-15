def dh_shared_secret(p, g, private_a, private_b):
    raise NotImplementedError


def verify_pkce_s256(code_verifier, code_challenge):
    raise NotImplementedError


def verify_jwt_hs256(token, secret, now):
    raise NotImplementedError
