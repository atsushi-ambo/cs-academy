def change_dir(cwd, target, home="/home/user"):
    """
    Simulate the shell 'cd' command and return the new normalized absolute path.
        cwd is an absolute path (no trailing slash except '/').
        target can be "" or "~" (go to home), an absolute path starting with '/',
        or a relative path (may contain '.' and '..').
        Example: change_dir("/home/user/app", "..") returns "/home/user".
        Example: change_dir("/tmp", "~", "/home/ada") returns "/home/ada".
    """
    if target == "" or target == "~":
        raw = home
    elif target.startswith("~/"):
        raw = home + target[1:]
    elif target.startswith("/"):
        raw = target
    elif cwd == "/":
        raw = "/" + target
    else:
        raw = cwd + "/" + target
    parts = []
    for piece in raw.split("/"):
        if piece == "" or piece == ".":
            continue
        if piece == "..":
            if parts:
                parts.pop()
        else:
            parts.append(piece)
    return "/" + "/".join(parts)


def make_dir(dirs, cwd, name):
    """
    Simulate 'mkdir <name>' inside cwd without mutating the input set.
        dirs is a set of existing absolute directory paths.
        cwd is an existing absolute directory path (no trailing slash except '/').
        name is a single folder name with no slashes.
        Return a new sorted list of directory paths including the new folder.
        If the target path already exists in dirs, return None.
        Example: make_dir({"/", "/app"}, "/app", "src") -> ["/", "/app", "/app/src"].
    """
    new_path = "/" + name if cwd == "/" else cwd + "/" + name
    if new_path in dirs:
        return None
    updated = set(dirs)
    updated.add(new_path)
    return sorted(updated)
