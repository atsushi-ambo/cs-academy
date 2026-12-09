import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class SendGroupMessage(unittest.TestCase):
    def test_assigns_seq_and_fans_out_excluding_sender(self):
        inboxes = {"bob": []}
        counters = {}
        msg1 = practice.send_group_message(
            "room-1", "alice", "hello", ["alice", "bob", "cara"], inboxes, counters
        )
        self.assertEqual(
            msg1,
            {"channel": "room-1", "seq": 1, "sender": "alice", "text": "hello"},
        )
        self.assertEqual(counters["room-1"], 1)
        self.assertNotIn("alice", inboxes)
        self.assertEqual(inboxes["bob"], [msg1])
        self.assertEqual(inboxes["cara"], [msg1])

        msg2 = practice.send_group_message(
            "room-1", "bob", "hi!", ["alice", "bob", "cara"], inboxes, counters
        )
        self.assertEqual(msg2["seq"], 2)
        self.assertEqual(inboxes["alice"], [msg2])
        self.assertEqual(inboxes["cara"], [msg1, msg2])


class SyncInbox(unittest.TestCase):
    def test_filters_and_sorts_missing_messages(self):
        messages = [
            {"seq": 5, "text": "c"},
            {"seq": 2, "text": "old"},
            {"seq": 4, "text": "b"},
            {"seq": 3, "text": "a"},
        ]
        result = practice.sync_inbox(messages, 2)
        self.assertEqual(
            result,
            {
                "messages": [
                    {"seq": 3, "text": "a"},
                    {"seq": 4, "text": "b"},
                    {"seq": 5, "text": "c"},
                ],
                "new_cursor": 5,
            },
        )
        self.assertEqual([m["seq"] for m in messages], [5, 2, 4, 3])

    def test_up_to_date_keeps_cursor(self):
        messages = [{"seq": 1, "text": "a"}, {"seq": 2, "text": "b"}]
        self.assertEqual(
            practice.sync_inbox(messages, 2),
            {"messages": [], "new_cursor": 2},
        )


class OnlineUsers(unittest.TestCase):
    def test_filters_active_users_sorted(self):
        heartbeats = {"cara": 95, "alice": 50, "bob": 70, "dave": None, "eve": 105}
        self.assertEqual(practice.online_users(heartbeats, 100, timeout=30), ["bob", "cara"])
        self.assertEqual(heartbeats, {"cara": 95, "alice": 50, "bob": 70, "dave": None, "eve": 105})

    def test_negative_timeout_raises(self):
        with self.assertRaises(ValueError):
            practice.online_users({"alice": 100}, 100, timeout=-1)
