def contract_holds(candidate, cases):
    raise NotImplementedError


def page_required(minutes, acknowledged):
    if minutes < 5:
        return False
    if acknowledged:
        return False
    return True


def page_names(events):
    raise NotImplementedError
