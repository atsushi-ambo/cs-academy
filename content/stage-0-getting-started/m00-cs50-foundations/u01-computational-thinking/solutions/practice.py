def halving_steps(pages):
    """Count how many times pages is halved until it is 1 or less."""
    steps = 0
    while pages > 1:
        pages //= 2
        steps += 1
    return steps


def ticket_price(age):
    """Return the admission price for a visitor of the given age."""
    if age < 6:
        return 0
    if age < 18:
        return 800
    if age >= 65:
        return 1000
    return 1500


def count_countdown(start):
    """Return a list counting down from start to 1."""
    result = []
    current = start
    while current > 0:
        result.append(current)
        current -= 1
    return result
