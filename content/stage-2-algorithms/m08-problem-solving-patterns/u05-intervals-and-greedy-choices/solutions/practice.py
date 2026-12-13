def merge_intervals(intervals):
    """Merge all overlapping [start, end] intervals into sorted non-overlapping lists."""
    if not intervals:
        return []
    ordered = sorted(intervals, key=lambda x: (x[0], x[1]))
    merged = [[ordered[0][0], ordered[0][1]]]
    for s, e in ordered[1:]:
        if s <= merged[-1][1]:
            if e > merged[-1][1]:
                merged[-1][1] = e
        else:
            merged.append([s, e])
    return merged


def max_non_overlapping(intervals):
    """Return the maximum number of non-overlapping intervals."""
    if not intervals:
        return 0
    ordered = sorted(intervals, key=lambda x: x[1])
    count = 0
    last_end = None
    for s, e in ordered:
        if last_end is None or s >= last_end:
            count += 1
            last_end = e
    return count


def min_meeting_rooms(intervals):
    """Return the minimum number of concurrent rooms needed for [start, end) meetings."""
    if not intervals:
        return 0
    starts = sorted(s for s, _ in intervals)
    ends = sorted(e for _, e in intervals)
    rooms = 0
    peak = 0
    e_idx = 0
    for s in starts:
        while ends[e_idx] <= s:
            rooms -= 1
            e_idx += 1
        rooms += 1
        if rooms > peak:
            peak = rooms
    return peak
