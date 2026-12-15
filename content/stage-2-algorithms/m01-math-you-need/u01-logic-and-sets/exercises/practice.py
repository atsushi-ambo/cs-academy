def implies_all(pairs):
    """Return True if p -> q holds for every (p, q) boolean pair in pairs.

    An empty iterable returns True (vacuous truth).
    """
    raise NotImplementedError


def permission_diff(required, granted):
    """Return (missing, extra) as sorted lists of permission names.

    missing: items in required that are not in granted.
    extra: items in granted that are not in required.
    """
    raise NotImplementedError


def classify_users(active, admins):
    """Classify users from two iterables into four sorted lists.

    Return a dict with keys:
    - "both": users in both active and admins
    - "only_active": users in active but not admins
    - "only_admins": users in admins but not active
    - "either": users in active or admins
    """
    raise NotImplementedError
