def validate_design_doc(doc):
    string_fields = {"title", "context", "slo"}
    ordered = ("title", "context", "goals", "non_goals", "slo", "tradeoffs")
    invalid = []
    for field in ordered:
        value = doc.get(field)
        if field in string_fields:
            if not isinstance(value, str) or not value.strip():
                invalid.append(field)
        else:
            if (
                not isinstance(value, list)
                or not value
                or not all(isinstance(item, str) and item.strip() for item in value)
            ):
                invalid.append(field)
    return invalid


def error_budget_minutes(availability_pct, window_days):
    if availability_pct <= 0 or availability_pct > 100 or window_days <= 0:
        raise ValueError("invalid slo")
    total_minutes = window_days * 1440
    return round(total_minutes * (100 - availability_pct) / 100, 2)


def score_architecture_options(options, weights):
    ranked = []
    for name, scores in options.items():
        total = sum(scores.get(criterion, 0) * weight for criterion, weight in weights.items())
        ranked.append((name, total))
    ranked.sort(key=lambda pair: (-pair[1], pair[0]))
    return ranked
