def stream_pieces(frames, target):
    pieces = []
    for stream, piece in frames:
        if stream == target:
            pieces.append(piece)
    return pieces


def tcp_visible(frames, missing):
    if not missing:
        return frames[:]
    return frames[: min(missing)]


def quic_visible(frames, missing):
    visible = []
    blocked = []
    for index in range(len(frames)):
        stream, piece = frames[index]
        if index in missing:
            blocked.append(stream)
        elif stream not in blocked:
            visible.append((stream, piece))
    return visible
