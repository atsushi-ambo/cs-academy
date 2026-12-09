def count_words(words):
    counts = {}
    for word in words:
        counts[word] = counts.get(word, 0) + 1
    return counts


def invert_unique(mapping):
    inverted = {}
    for key, value in mapping.items():
        if value in inverted:
            raise ValueError(f"Duplicate value: {value}")
        inverted[value] = key
    return inverted


def group_by_role(servers):
    groups = {}
    for host, role in servers:
        if role not in groups:
            groups[role] = []
        groups[role].append(host)
    return groups
