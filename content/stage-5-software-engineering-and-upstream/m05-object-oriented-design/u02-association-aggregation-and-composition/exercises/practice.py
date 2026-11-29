class DeployJob:
    """DeployJob(name, steps). steps is a list of zero-argument functions; keep your own copy.
    run(notifier) sends name + " started", then calls each step in order.
    If a step raises any Exception, send name + " failed at step N" (N counts from 1),
    skip the remaining steps, and return False.
    If all steps pass, send name + " done" and return True.
    The job only uses the notifier during the call: do not store it on the job.
    Example: DeployJob("web", [a, b]).run(n) sends "web started", then "web done"."""

    def __init__(self, name, steps):
        self.name = name
        self.steps = steps

    def run(self, notifier):
        raise NotImplementedError


class Team:
    """Team(name, servers=()). The team holds servers that exist outside it.
    add(server) appends the server unless that exact object is already there (compare with is).
    remove(server) removes that exact object and returns True, or returns False if it is not there.
    servers() returns a new list in order. size() returns the count.
    find(name) returns the first server whose .name equals name, or None.
    The team never copies or changes the servers. The constructor copies the given iterable.
    Example: after adding web twice, size() is 1 and servers()[0] is web."""

    def __init__(self, name, servers=()):
        self.name = name
        self.members = servers

    def add(self, server):
        raise NotImplementedError

    def remove(self, server):
        raise NotImplementedError

    def servers(self):
        raise NotImplementedError

    def size(self):
        raise NotImplementedError

    def find(self, name):
        raise NotImplementedError


class Service:
    """Service(name, check, notifier, max_failures=3). The check and the notifier are passed in.
    It uses only check.run() (True or False) and notifier.send(text).
    poll() runs the check. A pass sets the failure count to 0 and returns "up",
    after sending name + " recovered" if an alert was open.
    A fail adds 1 to the count. Below max_failures return "degraded".
    At max_failures or more return "down", and send name + " is down" only once per outage.
    failures is a read-only property. max_failures below 1 raises ValueError."""

    def __init__(self, name, check, notifier, max_failures=3):
        self.name = name

    def poll(self):
        raise NotImplementedError

    @property
    def failures(self):
        raise NotImplementedError
