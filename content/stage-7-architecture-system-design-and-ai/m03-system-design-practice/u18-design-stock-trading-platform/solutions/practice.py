def sort_book_side(orders, side):
    if side not in ("buy", "sell"):
        raise ValueError("side must be 'buy' or 'sell'")
    active = [order for order in orders if order["qty"] > 0]
    if side == "buy":
        return sorted(active, key=lambda o: (-o["price_cents"], o["seq"]))
    return sorted(active, key=lambda o: (o["price_cents"], o["seq"]))


def best_spread_cents(bids, asks):
    active_bids = [o for o in bids if o["qty"] > 0]
    active_asks = [o for o in asks if o["qty"] > 0]
    if not active_bids or not active_asks:
        return None
    best_bid = max(o["price_cents"] for o in active_bids)
    best_ask = min(o["price_cents"] for o in active_asks)
    return best_ask - best_bid


def match_limit_buy(asks, buy_order):
    price = buy_order["price_cents"]
    qty = buy_order["qty"]
    if type(price) is not int or price <= 0 or type(qty) is not int or qty <= 0:
        raise ValueError("Invalid buy_order price_cents or qty")
    ordered = sorted((a for a in asks if a["qty"] > 0), key=lambda a: (a["price_cents"], a["seq"]))
    remaining = qty
    trades = []
    for ask in ordered:
        if remaining == 0 or ask["price_cents"] > price:
            break
        fill = min(remaining, ask["qty"])
        trades.append({
            "buy_id": buy_order["order_id"],
            "sell_id": ask["order_id"],
            "price_cents": ask["price_cents"],
            "qty": fill,
        })
        ask["qty"] -= fill
        remaining -= fill
    asks[:] = [a for a in ordered if a["qty"] > 0]
    return {"trades": trades, "remaining_qty": remaining}
