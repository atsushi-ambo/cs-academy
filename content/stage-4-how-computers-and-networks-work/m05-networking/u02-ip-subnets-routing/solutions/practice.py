def same_subnet(ip_a, ip_b, prefix_len):
    import ipaddress

    net = ipaddress.IPv4Network(f"{ip_a}/{prefix_len}", strict=False)
    return ipaddress.IPv4Address(ip_b) in net


def route_lookup(routes, dst_ip):
    import ipaddress

    addr = ipaddress.IPv4Address(dst_ip)
    best_len = -1
    best_hop = None
    for cidr, hop in routes:
        net = ipaddress.IPv4Network(cidr, strict=False)
        if addr in net and net.prefixlen > best_len:
            best_len = net.prefixlen
            best_hop = hop
    return best_hop
