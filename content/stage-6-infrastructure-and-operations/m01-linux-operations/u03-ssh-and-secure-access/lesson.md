# SSH and secure access

## Why
You need to read service logs on a VM. SSH lets you use a remote account over an encrypted connection.

## Two directions of trust

```text
client <----- server host proof ---- server
client ------ user key proof ------> server
```

The client checks the server's identity. The server checks that the user can sign in to the requested account.

## Example

```python
known = {"library": "host-a"}
offered = "host-b"
print("known" if known["library"] == offered else "changed")
```

Expected output:

```text
changed
```

## Common mistakes
A passphrase protects the private key file. It has a different role from a remote account password.
Keep the private key local. Place the public key on the server only for an account you manage.
A key listed for one host tells you nothing about a different host.

## Real-world use
If a VM is rebuilt, use its trusted console to read the expected host key fingerprint.
Compare it before changing your trust settings. Escalate an unexpected change to the VM owner.

## Model explanation
I stop and compare the new fingerprint with the one from the VM console. I update trust after confirming the rebuild and the match. My user key proves my account identity, so it cannot verify the server.

## Summary
Check the server first. Then prove the user's identity for one account. Open a session only after both checks pass.
