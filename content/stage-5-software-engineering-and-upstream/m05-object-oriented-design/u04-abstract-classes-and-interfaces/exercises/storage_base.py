from abc import ABC, abstractmethod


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
