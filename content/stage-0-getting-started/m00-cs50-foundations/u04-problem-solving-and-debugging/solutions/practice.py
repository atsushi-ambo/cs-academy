def sum_inclusive(start, stop):
    if start > stop:
        return 0
    total = 0
    for n in range(start, stop + 1):
        total += n
    return total


def clean_positive_scores(scores):
    cleaned = []
    for s in scores:
        if 0 <= s <= 100:
            cleaned.append(s)
    return cleaned


def password_strength(pw):
    if len(pw) < 8:
        return "weak"
    has_letter = False
    has_digit = False
    for ch in pw:
        if ch.isalpha():
            has_letter = True
        if ch.isdigit():
            has_digit = True
    if has_letter and has_digit:
        return "strong"
    return "medium"
