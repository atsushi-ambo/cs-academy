def move_file(files, src, dst):
    """
    Simulate 'mv src dst' on an in-memory file dictionary without mutating files.
        If src is not in files, return None.
        Otherwise return a new dictionary where src is removed and dst holds
        src's text (overwriting any existing dst). If src == dst, return a copy.
        Example: move_file({"a.txt": "hi"}, "a.txt", "b.txt") -> {"b.txt": "hi"}.
    """
    if src not in files:
        return None
    updated = dict(files)
    content = updated.pop(src)
    updated[dst] = content
    return updated


def page_lines(lines, page, page_size):
    """
    Return the lines shown on a 1-based page in a pager like 'less'.
        page >= 1, page_size >= 1.
        Return a slice of lines for that page (empty list if page is past the end).
        Example: page_lines(["a", "b", "c", "d", "e"], 2, 2) -> ["c", "d"].
    """
    start = (page - 1) * page_size
    return list(lines[start : start + page_size])
