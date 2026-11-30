def leaf_ok(names, host, starts, ends, now):
    """Names is a 0–20 item list of lower case ASCII host names. Match host exactly, and
    require starts <= now <= ends using integer times. This model has no wildcard matching.
    Example: ['desk.example'], 'desk.example', 10, 20, 20 gives True.
    """
    raise NotImplementedError


def path_ok(chain, verified, trusted):
    """Chain is a leaf-to-root list of 0–20 short IDs, and trusted is a list of root IDs.
    Verified is a list of (child, issuer) tuples that passed signature checks. Return True only
    for a non-empty chain with a trusted last ID and all adjacent pairs in verified.
    """
    raise NotImplementedError


def certificate_result(trust_ok, time_ok, name_ok):
    """All inputs are Booleans from separate checks. Return 'trust', 'time', or 'name' for the
    first failed check in that order. Return 'OK' if all pass. Example: True, False, False
    gives 'time'.
    """
    raise NotImplementedError
