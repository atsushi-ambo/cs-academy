class Port:
    def __init__(self, value):
        self.value = value

    @property
    def value(self):
        return self._value

    @value.setter
    def value(self, new_value):
        if not isinstance(new_value, int) or not 1 <= new_value <= 65535:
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
        if not isinstance(value, int) or not 1 <= value <= 65535:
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


class Endpoint:
    def __init__(self, host, port):
        if not isinstance(port, int) or not 1 <= port <= 65535:
            raise ValueError("port must be an integer from 1 to 65535")
        self._host = host
        self._port = port

    @property
    def host(self):
        return self._host

    @property
    def port(self):
        return self._port

    def address(self):
        return self._host + ":" + str(self._port)

    def with_port(self, port):
        return Endpoint(self._host, port)

    def __eq__(self, other):
        return isinstance(other, Endpoint) and self._host == other._host and self._port == other._port

    def __hash__(self):
        return hash((self._host, self._port))
