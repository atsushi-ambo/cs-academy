def dh_shared_secret(p, g, private_a, private_b):
    pub_a = pow(g, private_a, p)
    pub_b = pow(g, private_b, p)
    shared = pow(pub_b, private_a, p)
    return (pub_a, pub_b, shared)


def verify_pkce_s256(code_verifier, code_challenge):
    import base64
    import hashlib
    import hmac

    digest = hashlib.sha256(code_verifier.encode("ascii")).digest()
    computed = base64.urlsafe_b64encode(digest).rstrip(b"=").decode("ascii")
    return hmac.compare_digest(computed, code_challenge)


def verify_jwt_hs256(token, secret, now):
    import base64
    import hashlib
    import hmac
    import json

    if not isinstance(token, str):
        return None
    parts = token.split(".")
    if len(parts) != 3:
        return None
    h_b64, p_b64, sig_b64 = parts

    def b64url_decode(segment):
        pad = "=" * (-len(segment) % 4)
        return base64.urlsafe_b64decode(segment + pad)

    try:
        header = json.loads(b64url_decode(h_b64).decode("utf-8"))
        if not isinstance(header, dict) or header.get("alg") != "HS256":
            return None
        signing_input = f"{h_b64}.{p_b64}".encode("ascii")
        expected_sig = base64.urlsafe_b64encode(
            hmac.new(secret.encode("utf-8"), signing_input, hashlib.sha256).digest()
        ).rstrip(b"=").decode("ascii")
        if not hmac.compare_digest(sig_b64, expected_sig):
            return None
        payload = json.loads(b64url_decode(p_b64).decode("utf-8"))
        if not isinstance(payload, dict):
            return None
    except Exception:
        return None

    if "exp" in payload:
        exp = payload["exp"]
        if not isinstance(exp, (int, float)) or not (now < exp):
            return None
    return payload
