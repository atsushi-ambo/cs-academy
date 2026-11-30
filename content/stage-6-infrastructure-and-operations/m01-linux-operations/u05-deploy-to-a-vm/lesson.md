# Deploy a site on a VM

## Why
A VM may move to a new address. People can keep visiting the same name if DNS points to the new VM.

## Three checks

```text
client -> DNS answer -> VM with TLS -> NGINX -> app
```

The client finds an address with DNS. TLS checks the site before NGINX returns an HTTP reply from the app.

## Example

```python
expected = {"192.0.2.20", "2001:db8::20"}
answers = ["192.0.2.20", "2001:db8::10"]
print(set(answers) == expected)
```

Expected output:

```text
False
```

The IPv4 answer is correct. The IPv6 answer still points to the old VM.

## Common mistakes
An A record covers IPv4. You need to check AAAA too.
A certificate for museum.example alone does not cover tickets.museum.example.
The date check passes at the certificate's `notAfter` time. It fails after that time.
Certificate issuance and serving the new certificate are separate steps.

## Real-world use
Put the web app behind NGINX. Add the subdomain at your DNS provider and point it at the VM.
For HTTP-01, Let’s Encrypt needs to reach the challenge on port 80.
Your ACME client can renew the certificate before it expires. Then check that the live server uses it.

## Model explanation
An old AAAA answer can still send an IPv6 client to the old VM. I query both A and AAAA and allow time for old answers to expire. Then I check the certificate for the requested name and request the health page.

## Summary
Verify the name's addresses first. Then test TLS for that name. Finally read the app's health reply.
