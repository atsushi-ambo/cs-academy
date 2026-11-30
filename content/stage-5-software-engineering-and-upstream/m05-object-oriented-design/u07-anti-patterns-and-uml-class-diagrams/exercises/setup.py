class Probe:
    def __init__(self, label):
        self.label = label


class MemorySink:
    def __init__(self):
        self.messages = []

    def send(self, message):
        self.messages.append(message)
