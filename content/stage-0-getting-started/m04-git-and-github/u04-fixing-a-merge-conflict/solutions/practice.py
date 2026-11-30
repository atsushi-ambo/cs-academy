def merge_value(base, current, incoming):
    """
    Return a pair (status, text). Each input is a string or None for absent.
    Return ('clean', value) if the two sides agree or just one differs from base.
    Return ('conflict', None) if both sides changed and disagree.
    Example: merge_value('20', '20', '45') returns ('clean', '45').
    Example: merge_value('20', '30', None) returns ('conflict', None).
    """
    if current == incoming:
        return ("clean", current)
    if current == base:
        return ("clean", incoming)
    if incoming == base:
        return ("clean", current)
    return ("conflict", None)


def conflicting_paths(paths, base, current, incoming):
    """
    Return a list of conflicting paths in the order given by paths.
    paths lists all file names once. Each snapshot maps present files to text.
    Use None for a missing file. A path conflicts if both sides changed from base
    and they differ from each other. Keep all inputs unchanged.
    Example: conflicting_paths(['log'], {'log': 'A'}, {}, {'log': 'B'})
    returns ['log']. A file removed by both sides does not conflict.
    """
    conflicts = []
    for path in paths:
        before = base.get(path)
        ours = current.get(path)
        theirs = incoming.get(path)
        if ours != before and theirs != before and ours != theirs:
            conflicts.append(path)
    return conflicts


def apply_resolutions(clean_files, conflicts, choices):
    """
    Return None if any name in conflicts lacks a choice. Otherwise return a new
    file map with the clean entries and resolved files. clean_files stores text.
    conflicts is a list of file names. choices maps names to text or None (delete).
    A chosen deletion must leave that file absent. Ignore choices outside conflicts.
    Keep all inputs unchanged. Use del result[path] to remove a key after checking it exists.
    Example: apply_resolutions({'a': 'old'}, ['a', 'b'], {'a': None, 'b': ''})
    returns {'b': ''}. A missing choice for b returns None.
    """
    result = clean_files.copy()
    for path in conflicts:
        if path not in choices:
            return None
        text = choices[path]
        if text is None:
            if path in result:
                del result[path]
        else:
            result[path] = text
    return result
