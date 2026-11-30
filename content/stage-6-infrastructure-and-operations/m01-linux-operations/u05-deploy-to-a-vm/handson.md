# Verify a practice deploy

These checks are optional and ungraded. Use a disposable VM and a subdomain you own.
Replace tickets.museum.example with that subdomain. The example name is reserved for lessons.
A public subdomain and a reachable VM are needed for the issuance exercise.

## Check DNS and the HTTP route

In your DNS provider, add an A record for your VM. Add AAAA only if the VM serves IPv6.
Set up NGINX to serve your named site. Provide a simple /health path returning HTTP 200.
For the HTTP-01 exercise, let port 80 reach NGINX. Let HTTPS traffic reach port 443.

```sh
dig +short tickets.museum.example A
dig +short tickets.museum.example AAAA
curl -sS -o /dev/null -w '%{http_code}\n' http://tickets.museum.example/health
```

The address replies should match the VM. An IPv4-only setup can have an empty AAAA answer.
The direct health route on HTTP should show 200 before you add a redirect to HTTPS.

## Test issuance and verify HTTPS

On the VM, with Certbot and its NGINX plugin installed, test HTTP-01 against the staging service.

```sh
sudo certbot certonly --nginx --dry-run -d tickets.museum.example
```

This tests issuance. To obtain and install a trusted certificate on this disposable site,
run `sudo certbot --nginx -d tickets.museum.example` and follow its prompts.
Check the outside view from your terminal. curl should verify TLS and print 200.

```sh
curl -sS -o /dev/null -w '%{http_code}\n' https://tickets.museum.example/health
```

On the VM, run `sudo certbot certificates` and note the practice certificate's name and expiry.
Test renewal with `sudo certbot renew --dry-run --cert-name tickets.museum.example`.
If Certbot chose a different name, use the one shown by the certificate listing.

## Check your notes
- Record both DNS replies and the HTTPS status number.
- Name the layer you would check if curl could not verify the certificate.
- Describe how you would verify that a renewed certificate is live.
