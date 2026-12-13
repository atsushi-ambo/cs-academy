def select_pods(pods, selector):
    raise NotImplementedError


def deployment_status(desired_replicas, pods, selector):
    raise NotImplementedError


def validate_deployment_manifest(manifest):
    raise NotImplementedError
