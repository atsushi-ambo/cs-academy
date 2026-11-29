def service_slug(label):
    """Trim leading and trailing whitespace. Replace each remaining space with a dash.
    label is a string of up to 100 characters. Keep the case and existing dashes.
    Example: service_slug("  cache west  ") returns "cache-west".
    """
    return label.strip().replace(" ", "-")


def timing_label(count, elapsed):
    """Return "jobs=NNNN seconds=S.SS". Zero-pad count to at least four digits.
    Show elapsed to exactly two decimal places using f-string rounding.
    count is an integer from 0 to 50,000. elapsed is a finite float from 0.0 to 1000.0.
    Example: timing_label(7, 1.375) returns "jobs=0007 seconds=1.38".
    """
    return f"jobs={count:04d} seconds={elapsed:.2f}"


def parse_event(line):
    """Return a tuple (level, service, message). Trim whitespace from each field.
    line is a string up to 500 characters. It has at least two pipes.
    The first two pipes separate the fields. The message may be empty or contain more pipes.
    Example: parse_event(" INFO | db | up | west ") returns ("INFO", "db", "up | west").
    """
    fields = line.split("|", 2)
    return (fields[0].strip(), fields[1].strip(), fields[2].strip())
