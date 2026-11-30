def choose_port(returns, low, high):
    for port in range(low, high + 1):
        if port not in returns:
            return port
    return None


def deliver_reply(packet, outside_ip, returns):
    source, destination = packet
    ip, port = destination
    if ip != outside_ip or port not in returns:
        return None
    return source, returns[port]


def reuse_port(returns, inside):
    for port in returns:
        if returns[port] == inside:
            return port
    return None
