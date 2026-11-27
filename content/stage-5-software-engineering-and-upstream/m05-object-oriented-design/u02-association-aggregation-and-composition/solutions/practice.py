class DeployJob:
    def __init__(self, name, steps):
        self._name = name
        self._steps = list(steps)

    def run(self, notifier):
        notifier.send(self._name + " started")
        for number, step in enumerate(self._steps, 1):
            try:
                step()
            except Exception:
                notifier.send(self._name + " failed at step " + str(number))
                return False
        notifier.send(self._name + " done")
        return True


class Team:
    def __init__(self, name, servers=()):
        self.name = name
        self._servers = []
        for server in servers:
            self.add(server)

    def _index(self, server):
        for index, member in enumerate(self._servers):
            if member is server:
                return index
        return -1

    def add(self, server):
        if self._index(server) == -1:
            self._servers.append(server)

    def remove(self, server):
        index = self._index(server)
        if index == -1:
            return False
        del self._servers[index]
        return True

    def servers(self):
        return list(self._servers)

    def size(self):
        return len(self._servers)

    def find(self, name):
        for server in self._servers:
            if server.name == name:
                return server
        return None


class Service:
    def __init__(self, name, check, notifier, max_failures=3):
        if max_failures < 1:
            raise ValueError("max_failures must be at least 1")
        self._name = name
        self._check = check
        self._notifier = notifier
        self._max_failures = max_failures
        self._failures = 0
        self._alerted = False

    @property
    def failures(self):
        return self._failures

    def poll(self):
        if self._check.run():
            if self._alerted:
                self._notifier.send(self._name + " recovered")
                self._alerted = False
            self._failures = 0
            return "up"
        self._failures += 1
        if self._failures < self._max_failures:
            return "degraded"
        if not self._alerted:
            self._notifier.send(self._name + " is down")
            self._alerted = True
        return "down"
