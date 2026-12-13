def mode_to_symbolic(mode):
    out = []
    for shift in (6, 3, 0):
        triplet = (mode >> shift) & 7
        out.append("r" if triplet & 4 else "-")
        out.append("w" if triplet & 2 else "-")
        out.append("x" if triplet & 1 else "-")
    return "".join(out)


def can_access(proc_uid, proc_groups, file_uid, file_gid, mode, perm):
    bit = {"r": 4, "w": 2, "x": 1}[perm]
    if proc_uid == 0:
        return True if perm in ("r", "w") else bool(mode & 0o111)
    if proc_uid == file_uid:
        triplet = (mode >> 6) & 7
    elif file_gid in proc_groups:
        triplet = (mode >> 3) & 7
    else:
        triplet = mode & 7
    return bool(triplet & bit)
