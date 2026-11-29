def to_cents(text):
    """Return a nonnegative price as whole cents. The text has no sign. It is whole dollars like '5',
    or dollars and exactly two decimals like '19.99' or '0.07'.
    Do not use float, round, Decimal or the / operator.
    Example: to_cents('19.99') gives 1999 and to_cents('5') gives 500.
    """
    if "." not in text:
        return int(text) * 100
    dollars, rest = text.split(".")
    return int(dollars) * 100 + int(rest)


def split_bill(total_cents, people):
    """Split total_cents between people (at least 1) as a list of whole cents.
    The shares must add up to total_cents. They may differ by at most one cent.
    Put the larger shares first. Input: total_cents from 0 to 10 ** 9.
    Do not use float or the / operator.
    Example: split_bill(100, 3) gives [34, 33, 33].
    """
    base = total_cents // people
    extra = total_cents % people
    shares = []
    for i in range(people):
        if i < extra:
            shares.append(base + 1)
        else:
            shares.append(base)
    return shares


def format_cents(cents):
    """Return whole cents as dollars text with exactly two decimals.
    Input: an integer from 0 to 10 ** 9.
    Use integer arithmetic. Do not call float(), round(), or format(), or use /. Integer f-string padding is allowed.
    Example: format_cents(1999) gives '19.99' and format_cents(5) gives '0.05'.
    """
    return str(cents // 100) + "." + str(cents % 100).zfill(2)


def nearly_equal(a, b, tolerance):
    """Return True when a and b are equal or differ by at most tolerance.
    Inputs are floats, and they can be inf or nan. A nan is never close to anything.
    Equal infinities count as close. Do not use math or isclose.
    Example: nearly_equal(0.1 + 0.2, 0.3, 1e-9) gives True.
    """
    return a == b or abs(a - b) <= tolerance
