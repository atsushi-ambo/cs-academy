class ReadableFile:
    def __init__(self, text=""):
        self._text = text

    def read(self):
        return self._text
