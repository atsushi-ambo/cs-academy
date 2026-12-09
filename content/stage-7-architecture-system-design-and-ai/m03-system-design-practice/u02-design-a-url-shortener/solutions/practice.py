def encode_base62(num):
    if type(num) is not int or num < 0:
        raise ValueError("num must be a non-negative integer")
    alphabet = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
    if num == 0:
        return "0"
    digits = []
    while num > 0:
        num, rem = divmod(num, 62)
        digits.append(alphabet[rem])
    return "".join(reversed(digits))


def decode_base62(code):
    if not isinstance(code, str) or not code:
        raise ValueError("code must be a non-empty string")
    alphabet = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
    index = {ch: i for i, ch in enumerate(alphabet)}
    total = 0
    for ch in code:
        if ch not in index:
            raise ValueError(f"invalid Base62 character: {ch}")
        total = total * 62 + index[ch]
    return total


def resolve_short_code(code, cache, db):
    if code in cache:
        return {"url": cache[code], "source": "cache"}
    if code in db:
        cache[code] = db[code]
        return {"url": db[code], "source": "db"}
    return None
