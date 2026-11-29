from dataclasses import dataclass


class Port:
    def __init__(self, value):
        self.value = value

    @property
    def value(self):
        return self._value

    @value.setter
    def value(self, new_value):
        if type(new_value) is not int or not 1 <= new_value <= 65535:
            raise ValueError("port must be an integer from 1 to 65535")
        self._value = new_value

    def is_privileged(self):
        return self._value < 1024


class Server:
    def __init__(self, name, port, tags=()):
        if not isinstance(name, str) or not name.strip():
            raise ValueError("name must be a non-empty string")
        self._name = name
        self.port = port
        self._tags = []
        for tag in tags:
            self.add_tag(tag)

    @property
    def name(self):
        return self._name

    @property
    def port(self):
        return self._port

    @port.setter
    def port(self, value):
        if type(value) is not int or not 1 <= value <= 65535:
            raise ValueError("port must be an integer from 1 to 65535")
        self._port = value

    @property
    def tags(self):
        return tuple(self._tags)

    def add_tag(self, tag):
        if not isinstance(tag, str) or not tag:
            raise ValueError("tag must be a non-empty string")
        if tag not in self._tags:
            self._tags.append(tag)

    def address(self):
        return self._name + ":" + str(self._port)


@dataclass(frozen=True)
class Endpoint:
    host: str
    port: int

    def __post_init__(self):
        if type(self.port) is not int or not 1 <= self.port <= 65535:
            raise ValueError("port must be an integer from 1 to 65535")

    def address(self):
        return self.host + ":" + str(self.port)

    def with_port(self, port):
        return Endpoint(self.host, port)
