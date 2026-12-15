def audit_container_spec(container):
    violations = []
    image = container.get("image")
    if not isinstance(image, str) or ":" not in image or image.endswith(":latest"):
        violations.append("mutable_tag")
    if not container.get("readinessProbe"):
        violations.append("missing_readiness")
    if not container.get("livenessProbe"):
        violations.append("missing_liveness")

    resources = container.get("resources")
    reqs = resources.get("requests") if isinstance(resources, dict) else None
    lims = resources.get("limits") if isinstance(resources, dict) else None
    if not (
        isinstance(reqs, dict)
        and reqs.get("cpu")
        and reqs.get("memory")
        and isinstance(lims, dict)
        and lims.get("cpu")
        and lims.get("memory")
    ):
        violations.append("missing_resources")

    sec = container.get("securityContext")
    if not isinstance(sec, dict) or sec.get("runAsNonRoot") is not True:
        violations.append("root_user")

    return sorted(violations)


def evaluate_rollout(desired, ready, updated, unavailable, max_unavailable):
    if unavailable > max_unavailable:
        return "degraded"
    if ready == desired and updated == desired and unavailable == 0:
        return "complete"
    return "progressing"


def plan_ci_stages(changed_files):
    needed = {"lint"}
    for path in changed_files:
        if path.endswith(".py"):
            needed.update({"unit_tests", "docker_build", "deploy_staging"})
        if path == "Dockerfile" or path.endswith("/Dockerfile"):
            needed.update({"docker_build", "deploy_staging"})
        if path.startswith("k8s/"):
            needed.update({"manifest_check", "deploy_staging"})
    order = ["lint", "unit_tests", "docker_build", "manifest_check", "deploy_staging"]
    return [stage for stage in order if stage in needed]
