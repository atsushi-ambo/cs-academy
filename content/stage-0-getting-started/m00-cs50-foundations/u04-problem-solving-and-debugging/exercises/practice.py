def sum_inclusive(start, stop):
    """
    Return the sum of all integers from start through stop, inclusive.
    Return 0 if start > stop.

    Example: sum_inclusive(1, 4) returns 10.
    Example: sum_inclusive(5, 3) returns 0.
    """
    raise NotImplementedError("Handle start > stop, then sum range(start, stop + 1).")


def clean_positive_scores(scores):
    """
    Return a NEW list containing only scores satisfying 0 <= s <= 100,
    preserving order. Do NOT mutate the caller's scores list.

    Example: clean_positive_scores([-5, 0, 82, 101, 100]) returns [0, 82, 100].
    """
    raise NotImplementedError("Build a new list keeping only 0 <= s <= 100.")


def password_strength(pw):
    """
    Classify password strength:
    - "weak" if len(pw) < 8
    - "strong" if len(pw) >= 8 and pw has at least one letter (ch.isalpha())
      and at least one digit (ch.isdigit())
    - "medium" otherwise

    Example: password_strength("abc123") returns "weak".
    Example: password_strength("abc12345") returns "strong".
    """
    raise NotImplementedError("Check length first, then scan for letters and digits.")
