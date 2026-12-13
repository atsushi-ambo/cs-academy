def audit_container_spec(container):
    raise NotImplementedError


def evaluate_rollout(desired, ready, updated, unavailable, max_unavailable):
    raise NotImplementedError


def plan_ci_stages(changed_files):
    raise NotImplementedError
