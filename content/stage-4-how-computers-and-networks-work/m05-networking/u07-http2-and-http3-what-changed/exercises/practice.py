def stream_pieces(frames, target):
    """Frames is a list of up to 100 (stream ID, piece) tuples in arrival order. Stream IDs are
    short strings. Return a new list of pieces for target in that order. Keep duplicates.
    Example: [('i', 'A'), ('m', 'B'), ('i', 'C')], 'i' gives ['A', 'C'].
    """
    raise NotImplementedError


def tcp_visible(frames, missing):
    """Frames is an ordered list of up to 100 (stream, piece) tuples. Missing is a list of
    valid zero-based slot indexes that are unavailable. Return a new list before the first gap,
    or a copy of every frame if no slot is missing. Example: [('i', 'A'), ('m', 'B')], [1]
    gives [('i', 'A')].
    """
    raise NotImplementedError


def quic_visible(frames, missing):
    """Frames is a list of up to 100 (stream, piece) tuples in send order. Missing lists valid
    zero-based slots. Return a new list in that order, skipping each missing slot and later
    slots of its stream. Example: [('i', 'A'), ('m', 'B'), ('i', 'C')], [0] gives [('m', 'B')].
    """
    raise NotImplementedError
