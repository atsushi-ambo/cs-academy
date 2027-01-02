def halving_steps(pages):
    """Count how many times pages is halved until it is 1 or less.

    While pages > 1, replace pages with pages // 2 and increment steps.
    Return 0 for any input where pages <= 1.

    Examples:
        halving_steps(0) -> 0
        halving_steps(1) -> 0
        halving_steps(2) -> 1
        halving_steps(1024) -> 10
    """
    raise NotImplementedError("Implement halving_steps")


def ticket_price(age):
    """Return the admission price for a visitor of the given age.

    Pricing rules:
        - age < 6  -> 0
        - age < 18 -> 800
        - age >= 65 -> 1000
        - otherwise -> 1500
    """
    raise NotImplementedError("Implement ticket_price")


def count_countdown(start):
    """Return a list counting down from start to 1.

    If start <= 0, return an empty list [].

    Examples:
        count_countdown(3) -> [3, 2, 1]
        count_countdown(0) -> []
    """
    raise NotImplementedError("Implement count_countdown")
