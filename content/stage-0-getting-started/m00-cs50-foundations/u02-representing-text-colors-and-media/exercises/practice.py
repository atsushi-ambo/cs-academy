def decode_ascii_codes(codes):
    """Convert a list of integer ASCII/Unicode codes into a string using chr().

    Examples:
        decode_ascii_codes([72, 105]) -> "Hi"
        decode_ascii_codes([]) -> ""
    """
    raise NotImplementedError("Implement decode_ascii_codes")


def rgb_to_hex(r, g, b):
    """Clamp r, g, b into 0..255 and return an uppercase #RRGGBB hex string.

    Examples:
        rgb_to_hex(255, 128, 0) -> "#FF8000"
        rgb_to_hex(-5, 300, 15) -> "#00FF0F"
    """
    raise NotImplementedError("Implement rgb_to_hex")


def utf8_byte_size(text):
    """Return the number of bytes needed to encode text in UTF-8.

    Examples:
        utf8_byte_size("Hi") -> 2
        utf8_byte_size("あ") -> 3
    """
    raise NotImplementedError("Implement utf8_byte_size")
