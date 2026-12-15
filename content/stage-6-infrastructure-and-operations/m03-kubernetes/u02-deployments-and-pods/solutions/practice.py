def select_pods(pods, selector):
    matched = [
        pod["name"]
        for pod in pods
        if all(pod["labels"].get(k) == v for k, v in selector.items())
    ]
    return sorted(matched)


def deployment_status(desired_replicas, pods, selector):
    matching = [
        pod
        for pod in pods
        if all(pod["labels"].get(k) == v for k, v in selector.items())
    ]
    ready = sum(1 for pod in matching if pod["phase"] == "Running")
    return {
        "desired": desired_replicas,
        "ready": ready,
        "missing": max(0, desired_replicas - ready),
        "available": ready >= desired_replicas,
    }


def validate_deployment_manifest(manifest):
    errors = []
    if manifest.get("kind") != "Deployment":
        errors.append("wrong_kind")
    spec = manifest.get("spec") or {}
    replicas = spec.get("replicas")
    if type(replicas) is not int or replicas < 0:
        errors.append("invalid_replicas")
    selector = spec.get("selector") or {}
    template = spec.get("template") or {}
    template_labels = template.get("labels") or {}
    if not selector or not all(template_labels.get(k) == v for k, v in selector.items()):
        errors.append("selector_mismatch")
    if not template.get("containers"):
        errors.append("no_containers")
    return errors
