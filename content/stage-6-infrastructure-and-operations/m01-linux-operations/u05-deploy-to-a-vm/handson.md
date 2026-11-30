# Verify a practice deploy

These checks are optional and ungraded. Use a disposable VM and a subdomain you own.
Replace tickets.museum.example with that subdomain. The example name is reserved for lessons.
A public subdomain and a reachable VM are needed for the issuance exercise.

The steps use a Debian or Ubuntu VM with Python 3, NGINX running, and Certbot with its NGINX plugin installed.
Run `dig` and the public `curl` checks from a client outside the VM.

## Start a loopback app

On the VM, use a dedicated terminal and an unused port 18081. This app serves one sample file from a fresh directory.

```sh
lab=$(mktemp -d) &&
    printf 'ticket lab healthy\n' > "$lab/health" &&
    python3 -m http.server 18081 --bind 127.0.0.1 --directory "$lab"
```

Wait until your app reports it is serving on port 18081. Keep that terminal open.
In another VM terminal, check `curl -fsS http://127.0.0.1:18081/health`. Expect `ticket lab healthy`.

## Route the named site to the app

Save this server block as `/etc/nginx/sites-available/tickets-lab`. Replace the sample name in `server_name`.
Remove the IPv6 `listen` line for an IPv4-only VM. Use a new site file on the lab VM.

```nginx
server {
    listen 80;
    listen [::]:80;
    server_name tickets.museum.example;

    location = /health {
        proxy_pass http://127.0.0.1:18081;
    }

    location / {
        return 404;
    }
}
```

Enable the site in the VM. The reload runs only if the syntax check passes.

```sh
sudo ln -s /etc/nginx/sites-available/tickets-lab /etc/nginx/sites-enabled/tickets-lab &&
    sudo nginx -t &&
    sudo systemctl reload nginx
```

Stop if any command fails. Check that this name has only one matching site per address and port.
Run the following on the VM. Expect `ticket lab healthy` again. The Host header selects the named site.

```sh
curl -fsS -H 'Host: tickets.museum.example' http://127.0.0.1/health
```

## Check DNS and the public HTTP route

In your DNS provider, add an A record for your VM. Add AAAA only if the VM serves IPv6.
For the HTTP-01 exercise, let port 80 reach NGINX. Let HTTPS traffic reach port 443.

```sh
dig +short tickets.museum.example A
dig +short tickets.museum.example AAAA
curl -fsS -w '%{http_code}\n' http://tickets.museum.example/health
```

The address replies should match the VM. An IPv4-only setup can have an empty AAAA answer.
The HTTP route should show `ticket lab healthy` and `200` before you add a redirect to HTTPS.

## Test issuance and verify HTTPS

On the VM, with Certbot and its NGINX plugin installed, test HTTP-01 against the staging service.

```sh
sudo certbot certonly --nginx --dry-run -d tickets.museum.example
```

If the test succeeds, save a copy of your site file. Certbot will edit the NGINX configuration to serve HTTPS.
Install a trusted certificate with `sudo certbot --nginx -d tickets.museum.example` and follow its prompts.
Inspect the resulting site. With AAAA published, check that it also listens on IPv6 port 443.
If the IPv6 listener is missing, add `listen [::]:443 ssl;` to the same HTTPS server block.
Run `sudo nginx -t && sudo systemctl reload nginx` after any edit.

From the outside client, run both `dig` commands again. Test every address they list.
Replace the sample IPs below with one actual address at a time. Skip IPv6 only if there is no AAAA record.

```sh
curl -q --noproxy '*' -fsS -w '%{http_code}\n' \
    --resolve 'tickets.museum.example:443:192.0.2.20' https://tickets.museum.example/health
curl -q --noproxy '*' -fsS -w '%{http_code}\n' \
    --resolve 'tickets.museum.example:443:[2001:db8::20]' https://tickets.museum.example/health
```

Repeat the matching command for each published address. Use a client with IPv6 access to test AAAA addresses.
`--resolve` picks the address while curl still uses the URL name to select the site and verify its certificate.
`-q` skips your curl settings file. `--noproxy '*'` makes curl connect directly.
Keep TLS verification on. Each command should exit successfully and show `ticket lab healthy` and `200`.
If any address fails, check its DNS entry, listener, firewall, and site configuration before calling the deploy ready.

On the VM, run `sudo certbot certificates` and note the practice certificate's name and expiry.
Test renewal with `sudo certbot renew --dry-run --cert-name tickets.museum.example`.
If Certbot chose a different name, use the one shown by the certificate listing.

## Check your notes
- Record both DNS replies and the verified HTTPS result for each address.
- Name the layer you would check if curl could not verify the certificate.
- Describe how you would verify that a renewed certificate is live.
