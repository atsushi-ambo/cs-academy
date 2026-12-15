def parse_instructions(dockerfile_text):
    result = []
    for raw in dockerfile_text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split(None, 1)
        inst = parts[0].upper()
        arg = parts[1].strip() if len(parts) > 1 else ""
        result.append((inst, arg))
    return result


def check_cache_order(instructions):
    dep_idx = None
    src_idx = None
    for idx, (inst, arg) in enumerate(instructions):
        if inst != "COPY":
            continue
        if dep_idx is None and ("requirements.txt" in arg or "pyproject.toml" in arg):
            dep_idx = idx
        if src_idx is None and (arg.startswith(". ") or arg.startswith("./ ")):
            src_idx = idx
    if dep_idx is None or src_idx is None or dep_idx >= src_idx:
        return False
    return any(inst == "RUN" for inst, _ in instructions[dep_idx + 1 : src_idx])


def lint_dockerfile(dockerfile_text):
    instructions = []
    for raw in dockerfile_text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split(None, 1)
        instructions.append((parts[0].upper(), parts[1].strip() if len(parts) > 1 else ""))

    issues = []
    unpinned = False
    has_workdir = False
    shell_cmd = False
    for inst, arg in instructions:
        if inst == "FROM" and arg:
            image = arg.split()[0]
            if ":" not in image or image.endswith(":latest"):
                unpinned = True
        elif inst == "WORKDIR":
            has_workdir = True
        elif inst == "CMD":
            if not (arg.startswith("[") and arg.endswith("]")):
                shell_cmd = True

    if unpinned:
        issues.append("unpinned_latest")
    if not has_workdir:
        issues.append("missing_workdir")
    if shell_cmd:
        issues.append("shell_form_cmd")
    return issues
