import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class ReadTicket(unittest.TestCase):
    def test_read_without_changes(self):
        tickets = {1: "Door", 3: ""}
        self.assertEqual(practice.read_ticket(tickets, 3), (200, {"id": 3, "title": ""}))
        self.assertEqual(practice.read_ticket(tickets, 2), (404, {"error": "not found"}))
        self.assertEqual(practice.read_ticket({}, 2), (404, {"error": "not found"}))
        _, body = practice.read_ticket(tickets, 1)
        self.assertEqual(body, {"id": 1, "title": "Door"})
        body["title"] = "changed"
        self.assertEqual(tickets, {1: "Door", 3: ""})
        self.assertEqual(practice.read_ticket(tickets, 1), (200, {"id": 1, "title": "Door"}))


class CreateTicket(unittest.TestCase):
    def test_creation_and_header(self):
        tickets = {1: "Door", 4: "Lift"}
        self.assertEqual(practice.create_ticket(tickets, 8, "Door"), (201, {"Location": "/tickets/8"}))
        self.assertEqual(practice.create_ticket(tickets, 2, ""), (201, {"Location": "/tickets/2"}))
        self.assertEqual(tickets, {1: "Door", 4: "Lift", 8: "Door", 2: ""})


class DeleteTicket(unittest.TestCase):
    def test_delete_and_repeat(self):
        tickets = {4: "Door", 8: "", 10: "Door"}
        self.assertEqual(practice.delete_ticket(tickets, 8), (204, None))
        self.assertEqual(practice.delete_ticket(tickets, 4), (204, None))
        self.assertEqual(practice.delete_ticket(tickets, 4), (404, {"error": "not found"}))
        self.assertEqual(practice.delete_ticket({}, 2), (404, {"error": "not found"}))
        self.assertEqual(tickets, {10: "Door"})


if __name__ == "__main__":
    unittest.main()
