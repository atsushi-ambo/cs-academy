def read_note(path):
    with path.open("r", encoding="utf-8") as file:
        return file.read()


def count_prefix(path, prefix):
    count = 0
    with path.open("r", encoding="utf-8") as file:
        for line in file:
            if line.startswith(prefix):
                count += 1
    return count


def replace_report(target, text):
    from pathlib import Path
    from tempfile import TemporaryDirectory

    with TemporaryDirectory(dir=target.parent) as scratch:
        draft = Path(scratch) / "report.txt"
        draft.touch(mode=0o600)
        with draft.open("w", encoding="utf-8", newline="\n") as file:
            file.write(text)
        draft.replace(target)
