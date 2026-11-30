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
        self._limit_ms = limit_ms

    def label(self, ms):
        if ms >= self._limit_ms:
            return "slow"
        return "ok"


class ProbeGroup:
    def __init__(self, labels):
        self.probes = [Probe(label) for label in labels]


class Monitor:
    def __init__(self, rule, sink):
        self._rule = rule
        self._sink = sink

    def record(self, host, ms):
        if self._rule.label(ms) == "slow":
            self._sink.send("slow " + host)
            return True
        return False
