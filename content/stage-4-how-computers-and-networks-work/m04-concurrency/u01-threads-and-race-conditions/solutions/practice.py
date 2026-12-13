def run_interleaving(schedule, initial=0):
    shared = initial
    regs = {}
    for tid, op in schedule:
        if op == "load":
            regs[tid] = shared
        elif op == "add1":
            regs[tid] = regs.get(tid, 0) + 1
        elif op == "store":
            shared = regs.get(tid, 0)
    return shared


def letter_frequency(texts):
    partials = []
    for text in texts:
        local = {}
        for ch in text:
            if ch.isalpha():
                key = ch.lower()
                local[key] = local.get(key, 0) + 1
        partials.append(local)
    total = {}
    for local in partials:
        for key, count in local.items():
            total[key] = total.get(key, 0) + count
    return total
