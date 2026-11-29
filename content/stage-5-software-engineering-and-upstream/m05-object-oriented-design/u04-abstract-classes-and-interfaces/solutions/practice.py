class Storage(ABC):
    @abstractmethod
    def save(self, key, value):
        pass

    @abstractmethod
    def load(self, key):
        pass

    @abstractmethod
    def delete(self, key):
        pass

    @abstractmethod
    def keys(self):
        pass

    def load_or(self, key, default):
        value = self.load(key)
        return default if value is None else value

    def copy_to(self, other):
        copied = 0
        for key in self.keys():
            other.save(key, self.load(key))
            copied += 1
        return copied


class MemoryStorage(Storage):
    def __init__(self):
        self._data = {}

    def save(self, key, value):
        self._data[key] = value

    def load(self, key):
        return self._data.get(key)

    def delete(self, key):
        if key in self._data:
            del self._data[key]
            return True
        return False

    def keys(self):
        return sorted(self._data)


class FileStorage:
    def __init__(self, directory):
        self._directory = directory

    @staticmethod
    def _valid_key(key):
        return isinstance(key, str) and bool(key) and all(char.isalnum() or char in "-_" for char in key)

    def _path(self, key):
        if not self._valid_key(key):
            raise ValueError("key must be non-empty and use only letters, digits, - and _")
        return os.path.join(self._directory, key)

    def save(self, key, value):
        path = self._path(key)
        with open(path, "w", encoding="utf-8", newline="") as handle:
            handle.write(value)

    def load(self, key):
        path = self._path(key)
        if not os.path.isfile(path):
            return None
        with open(path, encoding="utf-8", newline="") as handle:
            return handle.read()

    def delete(self, key):
        path = self._path(key)
        if not os.path.isfile(path):
            return False
        os.remove(path)
        return True

    def keys(self):
        names = []
        for name in os.listdir(self._directory):
            if self._valid_key(name) and os.path.isfile(os.path.join(self._directory, name)):
                names.append(name)
        return sorted(names)


class CachedStorage:
    def __init__(self, backend):
        self._backend = backend
        self._cache = {}

    def save(self, key, value):
        self._backend.save(key, value)
        self._cache[key] = value

    def load(self, key):
        if key in self._cache:
            return self._cache[key]
        value = self._backend.load(key)
        if value is not None:
            self._cache[key] = value
        return value

    def delete(self, key):
        self._cache.pop(key, None)
        return self._backend.delete(key)

    def keys(self):
        return self._backend.keys()
