def format_debug_state(name, value):
    return f"{name}={value!r}"


def filter_by_level(records, min_level="INFO"):
    import logging

    levels = {
        "DEBUG": logging.DEBUG,
        "INFO": logging.INFO,
        "WARNING": logging.WARNING,
        "ERROR": logging.ERROR,
        "CRITICAL": logging.CRITICAL,
    }
    if min_level not in levels:
        raise ValueError(f"Unknown log level: {min_level}")
    threshold = levels[min_level]
    result = []
    for level_name, message in records:
        if level_name not in levels:
            raise ValueError(f"Unknown log level: {level_name}")
        if levels[level_name] >= threshold:
            result.append(message)
    return result


def collect_log_lines(entries, min_level="INFO"):
    import io
    import logging

    levels = {
        "DEBUG": logging.DEBUG,
        "INFO": logging.INFO,
        "WARNING": logging.WARNING,
        "ERROR": logging.ERROR,
        "CRITICAL": logging.CRITICAL,
    }
    if min_level not in levels:
        raise ValueError(f"Unknown log level: {min_level}")
    buf = io.StringIO()
    logger = logging.Logger("practice", level=levels[min_level])
    handler = logging.StreamHandler(buf)
    handler.setFormatter(logging.Formatter("%(levelname)s:%(message)s"))
    logger.addHandler(handler)
    for level_name, message in entries:
        if level_name not in levels:
            raise ValueError(f"Unknown log level: {level_name}")
        logger.log(levels[level_name], "%s", message)
    return buf.getvalue().splitlines()
