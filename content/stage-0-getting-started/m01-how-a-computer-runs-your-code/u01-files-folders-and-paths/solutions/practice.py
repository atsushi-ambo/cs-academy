def anchor_path(cwd, path):
    """
    Return an absolute path, keeping dot pieces for the next step.
        cwd is / or an absolute directory with no trailing slash.
        path is nonempty. It can be absolute or relative.
        Example: anchor_path('/team', '../report') returns '/team/../report'.
        Example: anchor_path('/', 'run') returns '/run'.
    """
    if path.startswith("/"):
        return path
    if cwd == "/":
        return cwd + path
    return cwd + "/" + path


def normalize_path(path):
    """
    Return an absolute path with one slash between names and no dot pieces.
        path starts with /. Skip empty pieces and '.'. For '..', remove the last
        name if one exists. At root, there is nothing to remove.
        Example: normalize_path('/ops//old/.././log/') returns '/ops/log'.
        Example: normalize_path('/../../') returns '/'.
        This model uses names only. It does not read the disk.
    """
    names = []
    for piece in path.split("/"):
        if piece == "" or piece == ".":
            continue
        if piece == "..":
            if names:
                names.pop()
        else:
            names.append(piece)
    return "/" + "/".join(names)


def open_from(files, cwd, name):
    """
    Look up a one-part relative file name in the model.
        files maps absolute paths to strings. cwd is / or an absolute folder
        with no final slash. name is nonempty with no slash, and is not . or ...
        Return the saved text or None when the file is absent.
        Example: open_from({'/ops/log': 'ok'}, '/ops', 'log') returns 'ok'.
        Example: open_from({}, '/', 'log') returns None.
        Keep files unchanged. None is Python's value for no result.
        Calling get with no fallback gives None for a missing key.
    """
    if cwd == "/":
        path = cwd + name
    else:
        path = cwd + "/" + name
    return files.get(path)
