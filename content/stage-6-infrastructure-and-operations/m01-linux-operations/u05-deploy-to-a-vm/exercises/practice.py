def lookup_addresses(records, name, kind):
    raise NotImplementedError


def certificate_status(host, names, now, not_after):
    raise NotImplementedError


def release_status(answers, expected, tls_ok, health):
    raise NotImplementedError
