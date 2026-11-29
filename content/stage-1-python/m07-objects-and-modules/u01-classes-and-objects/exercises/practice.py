class Counter:
    def __init__(self, start):
        raise NotImplementedError

    def add(self, amount):
        raise NotImplementedError


class Bin:
    def __init__(self, label, count):
        raise NotImplementedError

    def __repr__(self):
        raise NotImplementedError


class Inventory:
    def __init__(self, initial):
        raise NotImplementedError

    def quantity(self, name):
        raise NotImplementedError

    def add(self, name, amount):
        raise NotImplementedError

    def distinct_items(self):
        raise NotImplementedError
