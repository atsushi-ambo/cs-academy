# Hands-on

Save this script as `jwt_demo.py` in a scratch directory and run `python3 jwt_demo.py`.

```python
import base64, hashlib, hmac, json

def b64url(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")

secret = b"demo-signing-key"
h = b64url(json.dumps({"alg": "HS256", "typ": "JWT"}).encode())
p = b64url(json.dumps({"sub": "user-7", "exp": 1900000000}).encode())
sig = b64url(hmac.new(secret, f"{h}.{p}".encode(), hashlib.sha256).digest())

def check(token):
    hb, pb, sb = token.split(".")
    exp = b64url(hmac.new(secret, f"{hb}.{pb}".encode(), hashlib.sha256).digest())
    return hmac.compare_digest(sb, exp)

valid_token = f"{h}.{p}.{sig}"
tampered_p = b64url(json.dumps({"sub": "admin", "exp": 1900000000}).encode())
tampered_token = f"{h}.{tampered_p}.{sig}"
print(check(valid_token), check(tampered_token))
```

Expected output

```text
True False
```

Try decoding `p` with `base64.urlsafe_b64decode(p + "=" * (-len(p) % 4))` to confirm the claims are readable without `secret`.
