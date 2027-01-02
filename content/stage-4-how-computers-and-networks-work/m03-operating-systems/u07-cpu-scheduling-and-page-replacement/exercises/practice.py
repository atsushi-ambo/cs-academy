def round_robin_schedule(jobs, quantum):
    """Simulate preemptive Round Robin scheduling where all jobs arrive at t=0.

    Args:
        jobs: Sequence of (name, burst) tuples with positive burst times.
        quantum: Positive integer time slice per turn.

    Returns:
        List of (name, completion_time) tuples in the order jobs finish.

    Raises:
        ValueError: If quantum <= 0.
    """
    raise NotImplementedError("Implement round_robin_schedule")


def average_turnaround_sjf(jobs):
    """Compute average turnaround time for non-preemptive Shortest Job First.

    All jobs arrive at t=0. Return 0.0 for an empty list, otherwise return
    the average turnaround time rounded to 2 decimal places.
    """
    raise NotImplementedError("Implement average_turnaround_sjf")


def count_page_faults(pages, capacity, policy):
    """Count total page faults for a reference string under the given policy.

    Args:
        pages: Sequence of hashable page identifiers.
        capacity: Positive integer number of physical frames.
        policy: One of "fifo", "lru", or "opt" (Belady's optimal).

    Raises:
        ValueError: If capacity <= 0 or policy is not in ("fifo", "lru", "opt").
    """
    raise NotImplementedError("Implement count_page_faults")
