class PrefixFormatter:
    def __init__(self, prefix):
        self.prefix = prefix

    def format(self, message):
        return self.prefix + message


class MemorySink:
    def __init__(self):
        self.items = []

    def write(self, text):
        self.items.append(text)


class AlertService:
    def __init__(self, formatter, sink):
        self.formatter = formatter
        self.sink = sink

    def send(self, message):
        text = self.formatter.format(message)
        self.sink.write(text)
