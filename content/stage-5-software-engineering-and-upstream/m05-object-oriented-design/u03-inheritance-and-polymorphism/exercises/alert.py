class Alert:
    def __init__(self, text):
        self.text = text

    def severity(self):
        return 1

    def label(self):
        return "[" + str(self.severity()) + "] " + self.text
