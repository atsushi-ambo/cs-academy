import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class FanoutPost(unittest.TestCase):
    def test_push_for_regular_author(self):
        feeds = {"u2": ["p1"]}
        mode = practice.fanout_post("p2", "u1", ["u2", "u3"], feeds, celebrity_threshold=1000)
        self.assertEqual(mode, "push")
        self.assertEqual(feeds, {"u2": ["p2", "p1"], "u3": ["p2"]})

    def test_pull_for_celebrity_author(self):
        feeds = {"u2": ["p1"]}
        followers = [f"u{i}" for i in range(5)]
        mode = practice.fanout_post("p9", "celeb", followers, feeds, celebrity_threshold=5)
        self.assertEqual(mode, "pull")
        self.assertEqual(feeds, {"u2": ["p1"]})


class MergeFeeds(unittest.TestCase):
    def test_merges_dedupes_and_sorts_with_tie_break(self):
        f1 = [
            {"id": "p2", "ts": 50, "author": "a"},
            {"id": "p1", "ts": 30, "author": "a"},
        ]
        f2 = [
            {"id": "p3", "ts": 60, "author": "b"},
            {"id": "p0", "ts": 50, "author": "b"},
            {"id": "p2", "ts": 50, "author": "a"},
        ]
        result = practice.merge_feeds([f1, f2], 3)
        self.assertEqual([p["id"] for p in result], ["p3", "p0", "p2"])
        self.assertEqual(len(f1), 2)
        self.assertEqual(len(f2), 3)

    def test_empty_and_zero_limit(self):
        self.assertEqual(practice.merge_feeds([], 5), [])
        self.assertEqual(
            practice.merge_feeds([[{"id": "p1", "ts": 10, "author": "a"}]], 0),
            [],
        )


class PaginateFeed(unittest.TestCase):
    def test_first_and_next_pages(self):
        posts = [
            {"id": "p5", "ts": 500},
            {"id": "p4", "ts": 400},
            {"id": "p3", "ts": 300},
            {"id": "p2", "ts": 200},
        ]
        first = practice.paginate_feed(posts, None, 2)
        self.assertEqual(first, {"items": posts[:2], "next_cursor": 400})

        second = practice.paginate_feed(posts, first["next_cursor"], 2)
        self.assertEqual(second, {"items": posts[2:], "next_cursor": 200})

        third = practice.paginate_feed(posts, second["next_cursor"], 2)
        self.assertEqual(third, {"items": [], "next_cursor": None})

    def test_negative_limit_raises(self):
        with self.assertRaises(ValueError):
            practice.paginate_feed([], None, -1)
