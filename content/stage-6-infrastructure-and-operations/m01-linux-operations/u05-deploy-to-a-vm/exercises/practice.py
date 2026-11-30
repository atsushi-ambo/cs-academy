def lookup_addresses(records, name, kind):
    raise NotImplementedError


def certificate_status(host, names, now, expires_at):
    raise NotImplementedError


def release_status(answers, expected, tls_ok, health):
    raise NotImplementedError
