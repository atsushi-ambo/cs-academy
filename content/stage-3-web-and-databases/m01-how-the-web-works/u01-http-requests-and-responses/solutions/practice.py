def request_parts(line):
    return line.split(" ")


def header_value(lines, name):
    name = name.lower()
    for line in lines:
        key, value = line.split(":", 1)
        if key.lower() == name:
            return value.strip()
    return None


def response_summary(message):
    opening, body = message.split("\r\n\r\n", 1)
    status_line = opening.split("\r\n", 1)[0]
    code = int(status_line.split(" ", 2)[1])
    return code, body
