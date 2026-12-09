def fanout_post(post_id, author_id, followers, feeds, celebrity_threshold=1000):
    if len(followers) >= celebrity_threshold:
        return "pull"
    for follower in followers:
        feeds.setdefault(follower, []).insert(0, post_id)
    return "push"


def merge_feeds(feed_lists, limit):
    seen = set()
    unique = []
    for feed in feed_lists:
        for post in feed:
            if post["id"] not in seen:
                seen.add(post["id"])
                unique.append(post)
    unique.sort(key=lambda post: (-post["ts"], post["id"]))
    return unique[:limit]


def paginate_feed(posts, cursor_ts, limit):
    if limit < 0:
        raise ValueError("limit must be non-negative")
    if cursor_ts is None:
        page = posts[:limit]
    else:
        page = [post for post in posts if post["ts"] < cursor_ts][:limit]
    return {
        "items": page,
        "next_cursor": page[-1]["ts"] if page else None,
    }
