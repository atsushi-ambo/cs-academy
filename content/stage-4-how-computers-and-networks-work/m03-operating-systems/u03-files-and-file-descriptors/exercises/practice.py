def read_record(record, limit):
    raise NotImplementedError


def lowest_free(table):
    raise NotImplementedError


class FileTable:
    def __init__(self):
        self.table = {}

    def open(self, text):
        raise NotImplementedError

    def dup(self, fd):
        raise NotImplementedError

    def read(self, fd, limit):
        raise NotImplementedError

    def close(self, fd):
        raise NotImplementedError
