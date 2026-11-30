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
