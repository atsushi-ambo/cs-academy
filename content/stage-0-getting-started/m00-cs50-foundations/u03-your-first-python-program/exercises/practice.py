def format_greeting(name, role):
    """
    Return a greeting string formatted exactly as:
    "Hello, <name>! Welcome to CS Academy (<role>)."

    Example: format_greeting("Aoi", "Student")
    returns "Hello, Aoi! Welcome to CS Academy (Student)."
    """
    raise NotImplementedError("Use an f-string to format name and role.")


def add_text_numbers(a_text, b_text):
    """
    Strip surrounding whitespace from both strings, convert both to int,
    and return their sum as an integer.

    Example: add_text_numbers(" 12 ", "8") returns 20.
    """
    raise NotImplementedError("Strip whitespace and convert both strings with int().")


def receipt_line(item, price, qty):
    """
    Return a receipt summary line formatted exactly as:
    "<item> x<qty> = <price * qty> JPY"

    Example: receipt_line("Coffee", 300, 3) returns "Coffee x3 = 900 JPY".
    """
    raise NotImplementedError("Format the item, quantity, and computed total with an f-string.")
