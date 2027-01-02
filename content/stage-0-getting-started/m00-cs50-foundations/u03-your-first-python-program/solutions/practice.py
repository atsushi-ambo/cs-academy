def format_greeting(name, role):
    return f"Hello, {name}! Welcome to CS Academy ({role})."


def add_text_numbers(a_text, b_text):
    return int(a_text.strip()) + int(b_text.strip())


def receipt_line(item, price, qty):
    return f"{item} x{qty} = {price * qty} JPY"
