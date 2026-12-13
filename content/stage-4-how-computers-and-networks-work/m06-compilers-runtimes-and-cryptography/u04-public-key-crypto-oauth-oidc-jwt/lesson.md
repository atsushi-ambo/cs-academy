# Public-key cryptography, OAuth 2.0, OIDC, and JWT

## Why

Modern web applications rely on asymmetric cryptography to establish keys and prove identity over untrusted networks, and on OAuth 2.0 / OIDC / JWT to delegate API access and authenticate users safely.

## Building blocks

- **Diffie-Hellman**: Alice sends `g^a mod p`, Bob sends `g^b mod p`, and both compute `g^(a*b) mod p` without revealing `a` or `b`.
- **OAuth 2.0 + PKCE**: delegates *authorization* (access tokens). PKCE binds the redirect to the token exchange via `code_challenge = base64url(sha256(code_verifier))`.
- **OIDC**: layers *authentication* on OAuth 2.0 by returning a signed **JWT** ID token.
- **JWT (`header.payload.signature`)**: base64url-encoded JSON with a cryptographic signature — readable by anyone, tamper-evident when verified.

## Common mistakes

- Trusting `header["alg"]` blindly (allowing `"alg": "none"` downgrade attacks).
- Storing secrets in a JWT payload (JWTs are signed, not encrypted).
- Skipping `exp` validation or using `==` instead of `hmac.compare_digest`.

## Model explanation

OAuth 2.0 is an authorization protocol that grants a client an access token to call APIs on a user's behalf, while OIDC builds on OAuth 2.0 to provide authentication by issuing an ID token describing who signed in. A standard JWT is base64url-encoded and signed for integrity, not encrypted for confidentiality. Because anyone who intercepts the token can decode and read its payload, you must never store passwords or secrets in JWT claims.
