def with_label(labels, label):
    result = labels[:]
    result.append(label)
    return result


def collect_label(label, labels=None):
    if labels is None:
        labels = []
    labels.append(label)
    return labels


def count_label(labels, target):
    total = 0
    for label in labels:
        if label == target:
            total += 1
    return total
