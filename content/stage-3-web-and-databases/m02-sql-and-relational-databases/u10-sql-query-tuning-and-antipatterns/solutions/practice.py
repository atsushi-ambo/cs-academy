def find_orders_in_month_sargable(conn, year_month):
    if not isinstance(year_month, str) or len(year_month) != 7 or year_month[4] != "-":
        raise ValueError("invalid year_month")
    try:
        year = int(year_month[:4])
        month = int(year_month[5:])
    except ValueError as err:
        raise ValueError("invalid year_month") from err
    if not 1 <= month <= 12:
        raise ValueError("invalid year_month")

    start = f"{year:04d}-{month:02d}-01"
    if month == 12:
        end = f"{year + 1:04d}-01-01"
    else:
        end = f"{year:04d}-{month + 1:02d}-01"

    return conn.execute(
        """
        SELECT id, total_cents
        FROM orders
        WHERE created_at >= ? AND created_at < ?
        ORDER BY id
        """,
        (start, end),
    ).fetchall()


def batch_customer_totals(conn, customer_ids):
    if not customer_ids:
        return {}

    totals = {cid: 0 for cid in customer_ids}
    unique_ids = list(totals)
    placeholders = ", ".join("?" for _ in unique_ids)
    rows = conn.execute(
        f"""
        SELECT customer_id, SUM(total_cents)
        FROM orders
        WHERE customer_id IN ({placeholders})
        GROUP BY customer_id
        """,
        unique_ids,
    ).fetchall()
    for cid, amount in rows:
        totals[cid] = amount or 0
    return totals


def migrate_eav_to_typed(conn):
    rows = conn.execute(
        "SELECT entity_id, attr_name, attr_value FROM product_eav ORDER BY entity_id"
    ).fetchall()

    grouped = {}
    for entity_id, attr_name, attr_value in rows:
        grouped.setdefault(entity_id, {})[attr_name] = attr_value

    count = 0
    for entity_id in sorted(grouped):
        attrs = grouped[entity_id]
        sku = attrs.get("sku")
        if not isinstance(sku, str) or not sku.strip():
            raise ValueError(f"missing sku for {entity_id}")

        raw_price = attrs.get("price_cents")
        if raw_price is None:
            raise ValueError(f"missing price_cents for {entity_id}")
        price_cents = int(raw_price)
        if price_cents < 0:
            raise ValueError(f"negative price_cents for {entity_id}")

        raw_stock = attrs.get("in_stock", "0").strip().lower()
        if raw_stock in ("1", "true"):
            in_stock = 1
        elif raw_stock in ("0", "false"):
            in_stock = 0
        else:
            raise ValueError(f"invalid in_stock for {entity_id}")

        conn.execute(
            "INSERT INTO products (id, sku, price_cents, in_stock) VALUES (?, ?, ?, ?)",
            (entity_id, sku.strip(), price_cents, in_stock),
        )
        count += 1

    conn.commit()
    return count
