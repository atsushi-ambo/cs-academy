import sys
import unittest
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class ValidCards(unittest.TestCase):
    def test_optional_and_empty(self):
        self.assertIs(practice.valid_cards([], []), True)
        self.assertIs(practice.valid_cards(["a", "b"], []), True)
        self.assertIs(practice.valid_cards(["a", "b"], ["b"]), True)

    def test_duplicate_and_orphan(self):
        self.assertIs(practice.valid_cards(["a", "b"], ["a", "b", "a"]), False)
        self.assertIs(practice.valid_cards(["a"], ["b"]), False)
        servers, cards = ["a", "b"], ["b", "a"]
        self.assertIs(practice.valid_cards(servers, cards), True)
        self.assertEqual((servers, cards), (["a", "b"], ["b", "a"]))


class ServersBySite(unittest.TestCase):
    def test_row_order_and_empty_group(self):
        sites = ["e", "w", "n"]
        rows = [("db", "w"), ("web", "e"), ("api", "w")]
        result = practice.servers_by_site(sites, rows)
        self.assertEqual(result, {"e": ["web"], "w": ["db", "api"], "n": []})
        self.assertEqual(sites, ["e", "w", "n"])
        self.assertEqual(rows, [("db", "w"), ("web", "e"), ("api", "w")])

    def test_no_rows_and_separate_lists(self):
        self.assertEqual(practice.servers_by_site([], []), {})
        result = practice.servers_by_site(["x", "y"], [])
        result["x"].append("a")
        self.assertEqual(result["y"], [])


class AddLink(unittest.TestCase):
    def test_valid_new_and_duplicate(self):
        servers, checks = {"web", "db"}, {"cpu", "disk"}
        links = {("web", "cpu")}
        self.assertIs(practice.add_link(servers, checks, links, "web", "disk"), True)
        self.assertIs(practice.add_link(servers, checks, links, "db", "disk"), True)
        self.assertIs(practice.add_link(servers, checks, links, "web", "cpu"), False)
        self.assertEqual(links, {("web", "cpu"), ("web", "disk"), ("db", "disk")})
        self.assertEqual((servers, checks), ({"web", "db"}, {"cpu", "disk"}))

    def test_missing_on_either_side(self):
        links = {("db", "cpu")}
        self.assertIs(practice.add_link({"db"}, {"cpu"}, links, "other", "cpu"), False)
        self.assertIs(practice.add_link({"db"}, {"cpu"}, links, "db", "mem"), False)
        self.assertEqual(links, {("db", "cpu")})


if __name__ == "__main__":
    unittest.main()
