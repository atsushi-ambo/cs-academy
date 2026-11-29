class Port:
    """Keep a plain int from 1 to 65535 (bool is invalid) in the property `value`.
    Anything else raises ValueError: 0, 65536, the string "80", and None.
    Setting `value` later uses the same rule, and a rejected value leaves the old one.
    is_privileged() returns True when the value is below 1024.
    Example: Port(80).is_privileged() is True and Port(8080).is_privileged() is False."""

    def __init__(self, value):
        self._value = value

    @property
    def value(self):
        return self._value

    def is_privileged(self):
        raise NotImplementedError


class Server:
    """Server(name, port, tags=()).
    name: a non-empty string with a non-space character, else ValueError. Read-only (assigning raises AttributeError).
    port: a property, plain int 1-65535 (bool is invalid), checked in the constructor and the setter, else ValueError.
    tags: a read-only property that returns a tuple copy. The constructor copies the tags it is given.
    add_tag(tag): append a non-empty string once, ignore duplicates, else ValueError.
    address(): "name:port", for example "web01:80"."""

    def __init__(self, name, port, tags=()):
        self.name = name
        self.port = port
        self.tags = tags

    def add_tag(self, tag):
        raise NotImplementedError

    def address(self):
        raise NotImplementedError


class Endpoint:
    """Endpoint(host, port) cannot change after creation.
    host is a string and port is a plain int. Block ordinary attribute assignment with AttributeError.
    Equal host and port mean equal objects and equal hashes (they collapse in a set).
    address() returns host:port. with_port(port) returns a new Endpoint and leaves the original unchanged.
    A port outside 1-65535 or of any other type raises ValueError, in the constructor and in with_port.
    Example: Endpoint("web01", 80).with_port(8080).address() is "web01:8080"."""

    def __init__(self, host, port):
        self.host = host
        self.port = port

    def address(self):
        raise NotImplementedError

    def with_port(self, port):
        raise NotImplementedError
