def transfer_funds(conn, src, dst, amount):
    raise NotImplementedError


def withdraw_if_enough(conn, account_id, amount):
    raise NotImplementedError


def batch_insert_atomic(conn, rows):
    raise NotImplementedError
