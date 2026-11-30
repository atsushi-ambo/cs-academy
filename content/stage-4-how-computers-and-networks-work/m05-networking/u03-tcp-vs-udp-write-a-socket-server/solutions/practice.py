def stream_lines(chunks):
    parts = "".join(chunks).split("\n")
    return parts[:-1], parts[-1]


def udp_replies(packets):
    replies = []
    for sender, message in packets:
        replies.append((sender, "ack:" + message))
    return replies


def tcp_response(lines):
    replies = []
    for line in lines:
        if line == "status":
            replies.append("OK\n")
        else:
            replies.append("ERR\n")
    return "".join(replies)
