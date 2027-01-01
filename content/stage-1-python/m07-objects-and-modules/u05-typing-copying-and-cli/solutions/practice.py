from collections.abc import Callable


def add_item(item: str, bucket: list[str] | None = None) -> list[str]:
    if bucket is None:
        bucket = []
    bucket.append(item)
    return bucket


def apply_pipeline(values: list[str], transform: Callable[[str], str]) -> list[str]:
    return [transform(value) for value in values]


def parse_health_args(argv: list[str]) -> dict[str, object]:
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--host", required=True)
    parser.add_argument("--port", type=int, default=443)
    parser.add_argument("--verbose", action="store_true")
    args = parser.parse_args(argv)
    return {"host": args.host, "port": args.port, "verbose": args.verbose}
