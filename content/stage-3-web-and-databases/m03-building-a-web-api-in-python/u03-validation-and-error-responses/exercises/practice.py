def validate_user_payload(payload):
    raise NotImplementedError


def error_response(status, code, message, fields=None):
    raise NotImplementedError


def parse_and_validate_json(raw_body, validator):
    raise NotImplementedError
