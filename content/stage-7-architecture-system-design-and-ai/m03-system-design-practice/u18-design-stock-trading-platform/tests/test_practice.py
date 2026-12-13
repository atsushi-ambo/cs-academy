import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class SortBookSide(unittest.TestCase):
    def test_buy_and_sell_priority(self):
        orders = [
            {"order_id": "o1", "price_cents": 10000, "qty": 5, "seq": 3},
            {"order_id": "o2", "price_cents": 10100, "qty": 2, "seq": 2},
            {"order_id": "o3", "price_cents": 10100, "qty": 4, "seq": 1},
            {"order_id": "o4", "price_cents": 10200, "qty": 0, "seq": 0},
        ]
        buys = practice.sort_book_side(orders, "buy")
        self.assertEqual([o["order_id"] for o in buys], ["o3", "o2", "o1"])
        sells = practice.sort_book_side(orders, "sell")
        self.assertEqual([o["order_id"] for o in sells], ["o1", "o3", "o2"])

    def test_invalid_side(self):
        with self.assertRaises(ValueError):
            practice.sort_book_side([], "hold")


class BestSpreadCents(unittest.TestCase):
    def test_spread_and_empty_sides(self):
        bids = [{"price_cents": 9980, "qty": 10}, {"price_cents": 10010, "qty": 0}]
        asks = [{"price_cents": 10025, "qty": 5}, {"price_cents": 10050, "qty": 3}]
        self.assertEqual(practice.best_spread_cents(bids, asks), 45)
        self.assertIsNone(practice.best_spread_cents([], asks))
        self.assertIsNone(practice.best_spread_cents(bids, [{"price_cents": 10025, "qty": 0}]))


class MatchLimitBuy(unittest.TestCase):
    def test_partial_and_multi_level_fills(self):
        asks = [
            {"order_id": "s2", "price_cents": 10050, "qty": 4, "seq": 2},
            {"order_id": "s1", "price_cents": 10050, "qty": 3, "seq": 1},
            {"order_id": "s3", "price_cents": 10100, "qty": 5, "seq": 3},
        ]
        buy = {"order_id": "b1", "price_cents": 10075, "qty": 10, "seq": 4}
        result = practice.match_limit_buy(asks, buy)
        self.assertEqual(
            result["trades"],
            [
                {"buy_id": "b1", "sell_id": "s1", "price_cents": 10050, "qty": 3},
                {"buy_id": "b1", "sell_id": "s2", "price_cents": 10050, "qty": 4},
            ],
        )
        self.assertEqual(result["remaining_qty"], 3)
        self.assertEqual(asks, [{"order_id": "s3", "price_cents": 10100, "qty": 5, "seq": 3}])

    def test_invalid_buy_order(self):
        for bad in (
            {"order_id": "b", "price_cents": 0, "qty": 1, "seq": 1},
            {"order_id": "b", "price_cents": 100, "qty": 0, "seq": 1},
            {"order_id": "b", "price_cents": True, "qty": 1, "seq": 1},
        ):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                practice.match_limit_buy([], bad)
