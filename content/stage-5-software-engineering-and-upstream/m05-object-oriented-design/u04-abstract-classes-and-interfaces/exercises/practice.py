class Storage:
    """An abstract class (ABC and abstractmethod are already imported).
    Abstract methods: save(key, value), load(key), delete(key), keys().
    Concrete methods built only from those four:
    load_or(key, default) returns the loaded value, or default when load gives None.
    copy_to(other) saves every key from keys() into other and returns how many it copied."""

    def load_or(self, key, default):
        raise NotImplementedError

    def copy_to(self, other):
        raise NotImplementedError


class MemoryStorage(Storage):
    """A subclass of Storage (already defined) that keeps values in a dict.
    load of a missing key gives None. delete returns True if the key existed, else False.
    keys() returns a sorted list. Each object has its own dict.
    Example: after save("b", "2") and save("a", "1"), keys() is ["a", "b"]."""

    def __init__(self):
        self._data = {}

    def save(self, key, value):
        raise NotImplementedError

    def load(self, key):
        raise NotImplementedError

    def delete(self, key):
        raise NotImplementedError

    def keys(self):
        raise NotImplementedError


class FileStorage:
    """FileStorage(directory). It does not inherit from anything. The directory already exists. os is imported.
    save(key, value) writes the string value to a file named key.
    load(key) returns the text, or None when there is no such file.
    delete(key) removes the file and returns True, or returns False when it is missing.
    keys() returns the sorted file names.
    A key must be non-empty and use only letters, digits, "-" and "_".
    Anything else raises ValueError in save, load and delete, and nothing is written outside the directory."""

    def __init__(self, directory):
        self._directory = directory

    def save(self, key, value):
        raise NotImplementedError

    def load(self, key):
        raise NotImplementedError

    def delete(self, key):
        raise NotImplementedError

    def keys(self):
        raise NotImplementedError


class CachedStorage:
    """CachedStorage(backend). The backend is any object with save, load, delete and keys.
    save writes through to the backend and keeps the value in a cache dict.
    load returns the cached value without touching the backend; otherwise it calls backend.load
    and caches the answer unless it is None.
    delete removes the key from the cache and returns backend.delete(key).
    keys() returns backend.keys()."""

    def __init__(self, backend):
        self._backend = backend

    def save(self, key, value):
        raise NotImplementedError

    def load(self, key):
        raise NotImplementedError

    def delete(self, key):
        raise NotImplementedError

    def keys(self):
        raise NotImplementedError
