def leaf_ok(names, host, starts, ends, now):
    return host in names and starts <= now <= ends


def path_ok(chain, verified, trusted):
    if len(chain) == 0 or chain[-1] not in trusted:
        return False
    for index in range(len(chain) - 1):
        if (chain[index], chain[index + 1]) not in verified:
            return False
    return True


def certificate_result(trust_ok, time_ok, name_ok):
    if not trust_ok:
        return "trust"
    if not time_ok:
        return "time"
    if not name_ok:
        return "name"
    return "OK"
