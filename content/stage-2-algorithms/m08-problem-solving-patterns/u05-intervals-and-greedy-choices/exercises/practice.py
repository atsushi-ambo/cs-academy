def merge_intervals(intervals):
    """Merge all overlapping [start, end] intervals and return a sorted list of
    non-overlapping [start, end] lists without mutating the input.
    """
    raise NotImplementedError


def max_non_overlapping(intervals):
    """Return the maximum number of non-overlapping [start, end] intervals that
    can be selected. Intervals touching at endpoints (next_start == prev_end)
    do NOT overlap.
    """
    raise NotImplementedError


def min_meeting_rooms(intervals):
    """Return the minimum number of meeting rooms required for half-open
    intervals [start, end). A meeting starting at t can reuse a room freed at t.
    """
    raise NotImplementedError
