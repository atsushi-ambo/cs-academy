def choose_port(returns, low, high):
    """Returns maps occupied integer ports to endpoints. Search the inclusive interval 1 <= low
    <= high <= 65535. Return the lowest free port or None. Keep returns unchanged. Example: {7:
    ('inside', 9)}, 7, 8 gives 8.
    """
    raise NotImplementedError


def deliver_reply(packet, outside_ip, returns):
    """Packet is (source, destination), with endpoints (IP string, integer port). Accept only
    destination IP outside_ip and ports in returns. Return (source, saved inside endpoint), or
    None. Example: (('origin', 443), ('outside', 8)), 'outside', {8: ('home', 7)} gives
    (('origin', 443), ('home', 7)).
    """
    raise NotImplementedError


def reuse_port(returns, inside):
    """Returns maps up to 100 outside ports to distinct (IP, port) pairs. Return the outside
    port for an exact inside match or None. Keep returns unchanged. Example: {8: ('a', 7), 9:
    ('b', 7)}, ('b', 7) gives 9.
    """
    raise NotImplementedError
