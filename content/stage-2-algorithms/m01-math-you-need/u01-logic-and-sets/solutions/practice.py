def implies_all(pairs):
    """Return True if p -> q holds for every (p, q) boolean pair in pairs."""
    return all((not p) or q for p, q in pairs)


def permission_diff(required, granted):
    """Return (missing, extra) as sorted lists of permission names."""
    req = set(required)
    gr = set(granted)
    return sorted(req - gr), sorted(gr - req)


def classify_users(active, admins):
    """Classify users from two iterables into four sorted lists."""
    active_set = set(active)
    admin_set = set(admins)
    return {
        "both": sorted(active_set & admin_set),
        "only_active": sorted(active_set - admin_set),
        "only_admins": sorted(admin_set - active_set),
        "either": sorted(active_set | admin_set),
    }
