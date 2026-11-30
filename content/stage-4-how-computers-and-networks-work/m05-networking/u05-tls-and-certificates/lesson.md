# TLS and certificates

## Why

TLS protects a sign-in across an open network. The client must make sure it is talking to the right server.

## Diagram

```text
requested host -> matches names in [server certificate]
                                   signed by [intermediate]
                                   signed by [trusted root]
```

The client checks the host on the server certificate and verifies a path to trusted information it already has.

## Example

```python
name_ok = "desk.example" in ["desk.example"]
time_ok = 100 <= 201 <= 200
print(name_ok and time_ok)
```

Expected output is `False`. The name matches, but the current time is after the end of the window.

## Common mistakes

A public certificate does not contain the server's private key. SNI helps select a certificate but does not verify it.
Encryption alone cannot establish who runs the server. The model checks only a few parts of real verification.

## At work

Check the requested host, certificate time, and issuer path if a client reports a TLS failure.
Use a maintained TLS library. It handles signatures, revocation policy, and other rules.

## Summary

HTTPS protects HTTP with TLS. The client validates the server independently of the eventual HTTP status.

## Unit checkpoint

A certificate names the host and is within its validity window. Its issuer link fails. Explain the result and which check you would investigate.

## English model answer

The name check makes sure the certificate covers the host I asked for. The name can match even if the certificate has expired. The client must also trust the path to the issuer.
