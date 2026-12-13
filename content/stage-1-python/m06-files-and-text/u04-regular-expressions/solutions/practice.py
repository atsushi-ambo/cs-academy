def extract_ipv4s(text):
    import re

    candidates = re.findall(r"\b\d{1,3}(?:\.\d{1,3}){3}\b", text)
    valid = []
    for ip in candidates:
        octets = [int(part) for part in ip.split(".")]
        if all(0 <= num <= 255 for num in octets):
            valid.append(ip)
    return valid


def redact_tokens(text):
    import re

    return re.sub(r"token=[A-Za-z0-9_-]+", "token=[REDACTED]", text)


def parse_request_line(line):
    import re

    match = re.fullmatch(r"([A-Z]+) (/\S*) HTTP/(\d+\.\d+)", line.strip())
    return match.groups() if match else None
