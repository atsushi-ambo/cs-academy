def read_record(record, limit):
    start = record["offset"]
    part = record["text"][start:start + limit]
    record["offset"] = start + len(part)
    return part


def lowest_free(table):
    fd = 0
    while fd in table:
        fd += 1
    return fd


class FileTable:
    def __init__(self):
        self.table = {}

    def _lowest_free(self):
        fd = 0
        while fd in self.table:
            fd += 1
        return fd

    def open(self, text):
        fd = self._lowest_free()
        self.table[fd] = {"text": text, "offset": 0}
        return fd

    def dup(self, fd):
        if fd not in self.table:
            return None
        new_fd = self._lowest_free()
        self.table[new_fd] = self.table[fd]
        return new_fd

    def read(self, fd, limit):
        if fd not in self.table:
            return None
        record = self.table[fd]
        start = record["offset"]
        part = record["text"][start:start + limit]
        record["offset"] += len(part)
        return part

    def close(self, fd):
        if fd in self.table:
            del self.table[fd]
