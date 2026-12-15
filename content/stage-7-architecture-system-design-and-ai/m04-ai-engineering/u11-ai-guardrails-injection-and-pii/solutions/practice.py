def redact_pii(text):
    import re

    text, email_count = re.subn(
        r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", "[REDACTED_EMAIL]", text
    )
    text, ssn_count = re.subn(r"\b\d{3}-\d{2}-\d{4}\b", "[REDACTED_SSN]", text)
    text, phone_count = re.subn(r"\b\d{3}-\d{3}-\d{4}\b", "[REDACTED_PHONE]", text)
    return text, {"email": email_count, "ssn": ssn_count, "phone": phone_count}


def detect_prompt_injection(text):
    import re

    rules = {
        "override_instructions": r"ignore\s+(all\s+)?previous\s+instructions",
        "disregard_prior": r"disregard\s+all\s+prior",
        "reveal_system_prompt": r"reveal\s+(the\s+)?system\s+prompt",
        "bypass_safety": r"bypass\s+(all\s+)?safety",
    }
    matches = sorted(
        name for name, pattern in rules.items() if re.search(pattern, text, flags=re.IGNORECASE)
    )
    return {"flagged": bool(matches), "matches": matches}


def wrap_untrusted_context(doc_id, text):
    safe_id = str(doc_id).replace('"', "")
    safe_text = text.replace("<", "&lt;").replace(">", "&gt;")
    return f'<untrusted_doc id="{safe_id}">{safe_text}</untrusted_doc>'
