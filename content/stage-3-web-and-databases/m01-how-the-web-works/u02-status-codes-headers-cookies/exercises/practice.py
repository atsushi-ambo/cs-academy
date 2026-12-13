def status_class(code):
    raise NotImplementedError


def parse_cookie_header(header):
    raise NotImplementedError


def build_set_cookie(name, value, http_only=True, secure=True, max_age=None):
    raise NotImplementedError
