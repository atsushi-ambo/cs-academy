def stage_file(work, index, path):
    """
    Return an updated copy of the index. Set path to the text in work.
    work and index map paths to strings. path exists in work.
    Keep all other index entries. Do not change either input.
    Example: stage_file({'a': 'v2'}, {'a': 'v1', 'b': 'x'}, 'a')
    returns {'a': 'v2', 'b': 'x'}.
    """
    updated = index.copy()
    updated[path] = work[path]
    return updated


def make_commit(index, parent, message):
    """
    Return a new record with keys 'files', 'parent', and 'message'.
    index maps file paths to strings. Copy it so later edits cannot change the commit.
    parent is a commit ID or None. message is a string.
    Example: make_commit({'a': 'ok'}, None, 'start') returns
    {'files': {'a': 'ok'}, 'parent': None, 'message': 'start'}.
    """
    return {"files": index.copy(), "parent": parent, "message": message}


def log_messages(history, head):
    """
    Return a list of commit messages from newest to oldest.
    history maps IDs to records, each with 'parent' and 'message'.
    Start at head, which is a commit ID or None. Follow each parent until None.
    All parent IDs exist in history. There are no loops. Keep history unchanged.
    Example: log_messages({'A': {'parent': None, 'message': 'start'}}, 'A')
    returns ['start']. For head None, return [].
    """
    messages = []
    while head is not None:
        record = history[head]
        messages.append(record["message"])
        head = record["parent"]
    return messages
