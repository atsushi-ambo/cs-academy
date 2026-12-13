def validate_user_payload(payload):
    errors = {}
    name = payload.get("name")
    if not isinstance(name, str) or not name.strip() or len(name.strip()) > 50:
        errors["name"] = "must be a non-empty string up to 50 characters"

    age = payload.get("age")
    if isinstance(age, bool) or not isinstance(age, int) or not (0 <= age <= 150):
        errors["age"] = "must be an integer between 0 and 150"

    email = payload.get("email")
    if not isinstance(email, str) or "@" not in email:
        errors["email"] = "must be a valid email address"
    else:
        local, domain = email.split("@", 1)
        if not local.strip() or not domain.strip():
            errors["email"] = "must be a valid email address"

    return errors


def error_response(status, code, message, fields=None):
    err = {"code": code, "message": message}
    if fields:
        err["fields"] = dict(fields)
    return status, {"error": err}


def parse_and_validate_json(raw_body, validator):
    import json

    try:
        data = json.loads(raw_body)
    except (json.JSONDecodeError, TypeError):
        return 400, {
            "error": {
                "code": "invalid_json",
                "message": "Request body must be a JSON object",
            }
        }
    if not isinstance(data, dict):
        return 400, {
            "error": {
                "code": "invalid_json",
                "message": "Request body must be a JSON object",
            }
        }
    errors = validator(data)
    if errors:
        return 422, {
            "error": {
                "code": "validation_error",
                "message": "Invalid input",
                "fields": errors,
            }
        }
    return 200, data
