import base64
import hashlib
import hmac
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


def _make_jwt(header, payload, secret):
    enc = lambda d: base64.urlsafe_b64encode(json.dumps(d).encode("utf-8")).rstrip(b"=").decode("ascii")
    h, p = enc(header), enc(payload)
    if header.get("alg") == "none":
        sig = ""
    else:
        sig = base64.urlsafe_b64encode(
            hmac.new(secret.encode("utf-8"), f"{h}.{p}".encode("ascii"), hashlib.sha256).digest()
        ).rstrip(b"=").decode("ascii")
    return f"{h}.{p}.{sig}"


class DhSharedSecret(unittest.TestCase):
    def test_classic_and_large_modulus(self):
        self.assertEqual(practice.dh_shared_secret(23, 5, 6, 15), (8, 19, 2))
        pub_a, pub_b, shared = practice.dh_shared_secret(1000000007, 5, 123456, 789012)
        self.assertEqual(shared, pow(pub_a, 789012, 1000000007))
        self.assertEqual(shared, pow(pub_b, 123456, 1000000007))


class VerifyPkceS256(unittest.TestCase):
    def test_valid_and_invalid(self):
        verifier = "dBjftJeZ4CVP-mB92K27uhbUJU1p1r_wW1gFWFOEjXk"
        expected = base64.urlsafe_b64encode(
            hashlib.sha256(verifier.encode("ascii")).digest()
        ).rstrip(b"=").decode("ascii")
        self.assertTrue(practice.verify_pkce_s256(verifier, expected))
        self.assertFalse(practice.verify_pkce_s256(verifier + "x", expected))


class VerifyJwtHs256(unittest.TestCase):
    def test_valid_token(self):
        tok = _make_jwt({"alg": "HS256", "typ": "JWT"}, {"sub": "u1", "exp": 2000}, "my-secret")
        self.assertEqual(practice.verify_jwt_hs256(tok, "my-secret", 1500), {"sub": "u1", "exp": 2000})

    def test_rejects_expired_wrong_secret_none_alg_and_malformed(self):
        tok = _make_jwt({"alg": "HS256"}, {"sub": "u1", "exp": 2000}, "my-secret")
        self.assertIsNone(practice.verify_jwt_hs256(tok, "my-secret", 2000))
        self.assertIsNone(practice.verify_jwt_hs256(tok, "wrong-secret", 1500))
        none_tok = _make_jwt({"alg": "none"}, {"sub": "admin"}, "my-secret")
        self.assertIsNone(practice.verify_jwt_hs256(none_tok, "my-secret", 1500))
        self.assertIsNone(practice.verify_jwt_hs256("not.a.valid.jwt", "my-secret", 1500))
        self.assertIsNone(practice.verify_jwt_hs256("bad!token", "my-secret", 1500))
