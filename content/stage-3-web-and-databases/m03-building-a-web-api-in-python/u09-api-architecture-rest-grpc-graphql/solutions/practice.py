def keyset_paginate(items, after_id, limit):
    if limit < 1:
        raise ValueError("invalid limit")

    ordered = sorted(items, key=lambda item: item["id"])
    if after_id is not None:
        ordered = [item for item in ordered if item["id"] > after_id]

    page = ordered[:limit]
    has_more = len(ordered) > limit
    next_cursor = page[-1]["id"] if has_more and page else None
    return {"items": page, "next_cursor": next_cursor}


def gateway_route_and_limit(routes, path, request_times, now, window, limit):
    if window <= 0 or limit < 1:
        raise ValueError("invalid rate limit config")

    matches = [
        prefix
        for prefix in routes
        if path == prefix or path.startswith(prefix.rstrip("/") + "/")
    ]
    if not matches:
        return None

    best_prefix = max(matches, key=len)
    service = routes[best_prefix]
    cutoff = now - window
    recent = [ts for ts in request_times if cutoff < ts <= now]
    if len(recent) >= limit:
        return {"allowed": False, "service": service, "remaining": 0}
    return {"allowed": True, "service": service, "remaining": limit - len(recent) - 1}


def validate_and_project_graphql(query, record, max_depth):
    if max_depth < 1:
        raise ValueError("invalid max_depth")

    def depth_of(node):
        if not isinstance(node, dict) or not node:
            return 0
        return 1 + max(depth_of(child) for child in node.values())

    if depth_of(query) > max_depth:
        raise ValueError("query too deep")

    def project(spec, data):
        out = {}
        for key, subspec in spec.items():
            if key not in data:
                continue
            if isinstance(subspec, dict):
                if isinstance(data[key], dict):
                    out[key] = project(subspec, data[key])
            elif subspec is True:
                out[key] = data[key]
        return out

    return project(query, record)
