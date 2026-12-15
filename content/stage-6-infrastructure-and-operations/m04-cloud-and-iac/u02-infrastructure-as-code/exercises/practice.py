def plan_changes(current, desired):
    raise NotImplementedError


def detect_drift(state, live):
    raise NotImplementedError


def apply_plan(current, desired):
    raise NotImplementedError
