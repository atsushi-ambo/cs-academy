def expand_defines(tokens, macros):
    return [macros.get(tok, tok) for tok in tokens]


def missing_symbols(defined, needed):
    defined_set = set(defined)
    return sorted({sym for sym in needed if sym not in defined_set})
