def valid_cards(servers, card_ids):
    known = set(servers)
    seen = set()
    for server in card_ids:
        if server not in known or server in seen:
            return False
        seen.add(server)
    return True


def servers_by_site(sites, rows):
    groups = {}
    for site in sites:
        groups[site] = []
    for server, site in rows:
        groups[site].append(server)
    return groups


def add_link(servers, checks, links, server, check):
    pair = (server, check)
    if server not in servers or check not in checks or pair in links:
        return False
    links.add(pair)
    return True
