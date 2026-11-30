def contract_holds(candidate, cases):
    for minutes, acknowledged, expected in cases:
        if candidate(minutes, acknowledged) is not expected:
            return False
    return True


def page_required(minutes, acknowledged):
    return minutes >= 5 and not acknowledged


def page_names(events):
    names = []
    for name, minutes, acknowledged in events:
        if page_required(minutes, acknowledged):
            names.append(name)
    return names
