# Compare static and proxy replies

This optional lab uses NGINX and Python on your own disposable Linux VM. It is not graded.
The lab binds both servers to loopback. Use unused ports 18080 and 18081.
Run the commands in the VM. Use the directory printed by the first block to configure NGINX in the second terminal.

## Set up sample files

```sh
lab=$(mktemp -d)
mkdir -p "$lab/site" "$lab/app"
printf 'Hours: 9 to 5\n' > "$lab/site/hours.html"
printf 'Seats: 4\n' > "$lab/app/seats"
printf '%s\n' "$lab"
```

Save the following as `nginx.conf` inside that directory. Replace each appearance of `/tmp/REPLACE_ME` with the path printed above.

```nginx
pid /tmp/REPLACE_ME/nginx.pid;
error_log stderr;
events {}
http {
    access_log /tmp/REPLACE_ME/access.log;
    client_body_temp_path /tmp/REPLACE_ME/client_body_temp;
    proxy_temp_path /tmp/REPLACE_ME/proxy_temp;
    fastcgi_temp_path /tmp/REPLACE_ME/fastcgi_temp;
    uwsgi_temp_path /tmp/REPLACE_ME/uwsgi_temp;
    scgi_temp_path /tmp/REPLACE_ME/scgi_temp;
    server {
        listen 127.0.0.1:18080;
        root /tmp/REPLACE_ME/site;

        location = /api { return 308 /api/; }
        location /api/ { proxy_pass http://127.0.0.1:18081/; }
        location / { try_files $uri =404; }
    }
}
```

Run the app in the first terminal.

```sh
python3 -m http.server 18081 --bind 127.0.0.1 --directory "$lab/app"
```

In the second terminal, set `lab` to the printed path. Test the config before starting NGINX.

```sh
nginx -p "$lab/" -c "$lab/nginx.conf" -t
nginx -p "$lab/" -c "$lab/nginx.conf" -g 'daemon off;'
```

Stop if the first command reports an error. The test requires a standard Linux NGINX package.

## Read the replies

```sh
curl -sS http://127.0.0.1:18080/hours.html
curl -sS -o /dev/null -w '%{http_code}\n' http://127.0.0.1:18080/api
curl -sS http://127.0.0.1:18080/api/seats
```

Expect `Hours: 9 to 5`, then `308`, then `Seats: 4`.
Stop only the test app with Ctrl-C. Then ask curl for the status of the proxied request.

```sh
curl -sS -o /dev/null -w '%{http_code}\n' http://127.0.0.1:18080/api/seats
```

Expect 502. Check the access log in the lab directory and the error output in the NGINX terminal. Then stop your lab NGINX instance with Ctrl-C.

## Check your notes
- Which two paths did the app and the browser each see for seats?
- Which replies were made without asking the app?
- Explain why testing configuration syntax alone could not catch the stopped app.
