def ip_in_subnet(ip, cidr):
    import ipaddress

    network = ipaddress.ip_network(cidr, strict=False)
    return ipaddress.ip_address(ip) in network


def evaluate_iam(statements, action, resource):
    def matches(patterns, value):
        for pat in patterns:
            if pat == "*" or pat == value:
                return True
            if pat.endswith("*") and value.startswith(pat[:-1]):
                return True
        return False

    allowed = False
    for stmt in statements:
        if matches(stmt["actions"], action) and matches(stmt["resources"], resource):
            if stmt["effect"] == "Deny":
                return "deny"
            if stmt["effect"] == "Allow":
                allowed = True
    return "allow" if allowed else "deny"


def security_group_allows(rules, protocol, port, source_ip):
    import ipaddress

    addr = ipaddress.ip_address(source_ip)
    for rule in rules:
        if (
            rule["protocol"] == protocol
            and rule["from_port"] <= port <= rule["to_port"]
            and addr in ipaddress.ip_network(rule["source_cidr"], strict=False)
        ):
            return True
    return False
