def even_values(nums):
    for n in nums:
        if n % 2 == 0:
            yield n


def stream_errors(lines, keyword="ERROR"):
    for line in lines:
        if keyword in line:
            yield line.strip()


def take_window(iterable, start, count):
    from itertools import islice

    if count <= 0:
        return []
    return list(islice(iterable, start, start + count))
