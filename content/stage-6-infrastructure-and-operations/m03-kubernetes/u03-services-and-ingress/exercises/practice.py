def build_endpoints(pods, selector, target_port):
    raise NotImplementedError


def route_ingress(rules, host, path):
    raise NotImplementedError


def service_dns_name(service, namespace="default", cluster_domain="cluster.local"):
    raise NotImplementedError
