def total_minutes(outages):
    total = 0
    for minutes in outages:
        total += minutes
    return total


def split_minutes(minutes):
    return minutes // 60, minutes % 60


def first_over(delays, limit):
    for delay in delays:
        if delay > limit:
            return delay
    return None
