class PrefixFormatter:
    def __init__(self, prefix):
        raise NotImplementedError

    def format(self, message):
        raise NotImplementedError


class MemorySink:
    def __init__(self):
        raise NotImplementedError

    def write(self, text):
        raise NotImplementedError


class AlertService:
    def __init__(self, formatter, sink):
        raise NotImplementedError

    def send(self, message):
        raise NotImplementedError
