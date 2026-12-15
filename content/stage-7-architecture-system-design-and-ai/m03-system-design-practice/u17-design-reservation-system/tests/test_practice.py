import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class BookWithOptimisticLock(unittest.TestCase):
    def test_booking_conflict_and_sold_out(self):
        state = {"available": 2, "version": 5}
        first = practice.book_with_optimistic_lock(state, 1, 5)
        self.assertEqual(first, {"status": "booked", "available": 1, "version": 6})
        # Stale version from concurrent buyer
        stale = practice.book_with_optimistic_lock(state, 1, 5)
        self.assertEqual(stale, {"status": "conflict", "available": 1, "version": 6})
        # Insufficient remaining inventory with fresh version
        sold = practice.book_with_optimistic_lock(state, 2, 6)
        self.assertEqual(sold, {"status": "sold_out", "available": 1, "version": 6})

    def test_invalid_inputs(self):
        state = {"available": 5, "version": 0}
        for args in ((state, 0, 0), (state, -1, 0), (state, True, 0), (state, 1, -1), (state, 1, True)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                practice.book_with_optimistic_lock(*args)


class ActiveHeldSeats(unittest.TestCase):
    def test_ttl_expiry_and_status_filtering(self):
        holds = [
            {"hold_id": "h1", "seats": 2, "expires_at": 100, "status": "held"},
            {"hold_id": "h2", "seats": 3, "expires_at": 101, "status": "held"},
            {"hold_id": "h3", "seats": 4, "expires_at": 50, "status": "confirmed"},
            {"hold_id": "h4", "seats": 5, "expires_at": 500, "status": "cancelled"},
        ]
        self.assertEqual(practice.active_held_seats(holds, 100), 7)
        self.assertEqual(practice.active_held_seats(holds, 101), 4)

    def test_invalid_now_ts(self):
        for bad in (-1, True, "100"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                practice.active_held_seats([], bad)


class ConfirmReservation(unittest.TestCase):
    def test_confirm_replay_and_mismatch(self):
        store = {}
        first = practice.confirm_reservation(store, "req-1", "hold-a", 25000)
        self.assertEqual(
            first,
            {
                "idempotency_key": "req-1",
                "hold_id": "hold-a",
                "total_cents": 25000,
                "status": "confirmed",
                "replayed": False,
            },
        )
        replay = practice.confirm_reservation(store, "req-1", "hold-a", 25000)
        self.assertEqual(replay["replayed"], True)
        self.assertEqual(replay["hold_id"], "hold-a")
        with self.assertRaises(ValueError):
            practice.confirm_reservation(store, "req-1", "hold-b", 25000)
        with self.assertRaises(ValueError):
            practice.confirm_reservation(store, "req-1", "hold-a", 30000)

    def test_invalid_inputs(self):
        for args in (({}, "", "h1", 100), ({}, "k1", "", 100), ({}, "k1", "h1", 0), ({}, "k1", "h1", True)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                practice.confirm_reservation(*args)
