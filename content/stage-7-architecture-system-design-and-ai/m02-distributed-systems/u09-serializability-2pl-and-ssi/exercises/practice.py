def acquire_lock(lock_table, tx_id, key, mode):
    raise NotImplementedError


def has_deadlock(wait_for):
    raise NotImplementedError


def ssi_should_abort(rw_edges):
    raise NotImplementedError
