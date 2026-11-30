class Probe:
    def __init__(self, label):
        self.label = label


class MemorySink:
    def __init__(self):
        self.messages = []

    def send(self, message):
        self.messages.append(message)


class LatencyRule:
    def __init__(self, limit_ms):
        raise NotImplementedError


class ProbeGroup:
    def __init__(self, labels):
        raise NotImplementedError


class Monitor:
    def __init__(self, rule, sink):
        raise NotImplementedError
