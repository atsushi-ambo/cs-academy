class Counter:
    def __init__(self, start):
        self.count = start

    def add(self, amount):
        self.count += amount
        return self.count


class Bin:
    def __init__(self, label, count):
        self.label = label
        self.count = count

    def __repr__(self):
        return "Bin(" + repr(self.label) + ", " + str(self.count) + ")"


class Inventory:
    def __init__(self, initial):
        self.counts = initial.copy()

    def quantity(self, name):
        return self.counts.get(name, 0)

    def add(self, name, amount):
        total = self.quantity(name) + amount
        self.counts[name] = total
        return total

    def distinct_items(self):
        return len(self.counts)
