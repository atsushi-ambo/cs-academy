# Hands-on at home

Use OpenSSL 3 with a working trust store and an internet connection.
The example uses example.com as an ordinary TLS client destination.

```sh
openssl s_client -connect example.com:443 -servername example.com -verify_hostname example.com -verify_return_error -brief </dev/null
```

Look for `Verification: OK`. Output also names the TLS version.
If the command reports that it cannot find an issuer, check the tool's trust store before continuing.
Leave verification enabled.

Now keep `-connect` and `-servername` the same. Change only `-verify_hostname example.com` to `-verify_hostname wrong.invalid`.
The client should report a hostname mismatch and end with an error.
The server can still present the same certificate because the SNI name did not change.

- [ ] I saw a successful verification.
- [ ] I changed only the expected name and saw verification fail.
