def parse_requirement(line):
    clean = line.split("#", 1)[0].strip()
    if not clean:
        return None
    for op in ("==", ">=", "<=", "!=", "~=", ">", "<"):
        idx = clean.find(op)
        if idx != -1:
            return (clean[:idx].strip(), clean[idx:].strip())
    return (clean, "")


def module_to_path(module_name, is_package=False):
    if not module_name:
        raise ValueError("module_name must not be empty")
    segments = module_name.split(".")
    if not all(seg.isidentifier() for seg in segments):
        raise ValueError(f"Invalid module name: {module_name}")
    base = "/".join(segments)
    return f"{base}/__init__.py" if is_package else f"{base}.py"


def find_unpinned(requirements_text):
    unpinned = []
    for raw in requirements_text.splitlines():
        clean = raw.split("#", 1)[0].strip()
        if not clean:
            continue
        pkg, sep, ver = clean.partition("==")
        if sep and pkg.strip() and ver.strip():
            continue
        name = clean
        for op in (">=", "<=", "!=", "~=", ">", "<"):
            if op in name:
                name = name.split(op, 1)[0]
                break
        unpinned.append(name.strip())
    return unpinned
