class MemorySink:
    def __init__(self):
        self.messages = []

    def send(self, message):
        self.messages.append(message)


class NullSink:
    def send(self, message):
        return None


class LegacyLog:
    def __init__(self):
        self.entries = []

    def write(self, level, text):
        self.entries.append((level, text))


def make_sink(kind):
    if kind == "memory":
        return MemorySink()
    if kind == "quiet":
        return NullSink()
    raise ValueError("unknown sink")


class LogAdapter:
    def __init__(self, log):
        self._log = log

    def send(self, message):
        self._log.write("ALERT", message)


def deliver(messages, policy, sink):
    count = 0
    for message in messages:
        if policy(message):
            sink.send(message)
            count += 1
    return count
