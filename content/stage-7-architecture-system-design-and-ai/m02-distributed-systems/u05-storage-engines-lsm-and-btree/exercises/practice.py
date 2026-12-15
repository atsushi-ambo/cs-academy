def lookup_lsm(memtable, sstables, key):
    raise NotImplementedError


def compact_sstables(newer, older, drop_tombstones=False):
    raise NotImplementedError


def btree_search_leaf(keys, children, target):
    raise NotImplementedError
