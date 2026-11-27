class PageAlert(Alert):
    """A subclass of Alert (already defined: Alert(text), severity() is 1, label() is "[1] text").
    PageAlert(text, oncall) must call super().__init__ and super().label().
    Its severity() returns 3. Its label() returns the parent label plus " -> " plus oncall.
    Example: PageAlert("disk", "sam").label() is "[3] disk -> sam"."""

    def __init__(self, text, oncall):
        self.text = text
        self.oncall = oncall


def broadcast(channels, message):
    """Call channel.send(message) on each channel and return a list of the results, in order.
    If a send raises an Exception, store "error: " + str(error) for that channel and keep going.
    Do not ask what class a channel has: no isinstance, type, or __class__.
    Example: with Email and Pager channels the result is ["email: down", "page: down"]."""
    raise NotImplementedError


class WritableFile(ReadableFile):
    """A subclass of ReadableFile (already defined: ReadableFile(text="") keeps text, read() returns it).
    It starts from the same text. write(text) appends to the end.
    The inherited read() returns everything written so far. Do not define read again.
    Example: f = WritableFile("a"); f.write("b"); f.read() is "ab"."""

    def write(self, text):
        raise NotImplementedError
