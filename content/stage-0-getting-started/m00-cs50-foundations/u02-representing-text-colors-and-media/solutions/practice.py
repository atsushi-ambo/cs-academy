def decode_ascii_codes(codes):
    """Convert a list of integer ASCII/Unicode codes into a string using chr()."""
    return "".join(chr(code) for code in codes)


def rgb_to_hex(r, g, b):
    """Clamp r, g, b into 0..255 and return an uppercase #RRGGBB hex string."""
    rc = max(0, min(255, r))
    gc = max(0, min(255, g))
    bc = max(0, min(255, b))
    return f"#{rc:02X}{gc:02X}{bc:02X}"


def utf8_byte_size(text):
    """Return the number of bytes needed to encode text in UTF-8."""
    return len(text.encode("utf-8"))
