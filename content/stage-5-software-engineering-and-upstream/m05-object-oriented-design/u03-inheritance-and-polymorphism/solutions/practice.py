class PageAlert(Alert):
    def __init__(self, text, oncall):
        super().__init__(text)
        self.oncall = oncall

    def severity(self):
        return 3

    def label(self):
        return super().label() + " -> " + self.oncall


def broadcast(channels, message):
    results = []
    for channel in channels:
        try:
            results.append(channel.send(message))
        except Exception as error:
            results.append("error: " + str(error))
    return results


class WritableFile(ReadableFile):
    def write(self, text):
        self._text = self._text + text
