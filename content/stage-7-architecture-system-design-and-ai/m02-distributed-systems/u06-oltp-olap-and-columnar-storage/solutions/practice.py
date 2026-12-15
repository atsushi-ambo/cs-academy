def rows_to_columns(rows, columns):
    result = {col: [] for col in columns}
    for row in rows:
        for col in columns:
            result[col].append(row.get(col))
    return result


def rle_encode(values):
    runs = []
    for value in values:
        if runs and runs[-1][0] == value:
            runs[-1] = (value, runs[-1][1] + 1)
        else:
            runs.append((value, 1))
    return runs


def columnar_filter_sum(columns, filter_col, filter_val, sum_col):
    return sum(
        val
        for fval, val in zip(columns[filter_col], columns[sum_col])
        if fval == filter_val
    )
