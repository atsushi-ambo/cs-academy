import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class TransferPaths(unittest.TestCase):
    def test_upload(self):
        self.assertEqual(practice.transfer_paths("put", "/one", "/two/", "a.txt"),
                         ("/one/a.txt", "/two/a.txt"))

    def test_download_to_root(self):
        self.assertEqual(practice.transfer_paths("get", "/", "/two", "a.txt"),
                         ("/two/a.txt", "/a.txt"))

    def test_spaces_and_multiple_trailing_slashes(self):
        self.assertEqual(practice.transfer_paths("get", "/my folder//", "/remote space/", "daily count"),
                         ("/remote space/daily count", "/my folder/daily count"))


class MatchesDigest(unittest.TestCase):
    def test_empty(self):
        digest = "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
        self.assertIs(practice.matches_digest(b"", digest), True)
        self.assertIs(practice.matches_digest(b" ", digest), False)

    def test_known_digest(self):
        digest = "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
        self.assertIs(practice.matches_digest(b"abc", digest), True)
        self.assertIs(practice.matches_digest(b"acb", digest), False)

    def test_binary_data(self):
        from hashlib import sha256

        data = bytes([0, 255, 1])
        self.assertIs(practice.matches_digest(data, sha256(data).hexdigest()), True)


class PublishStatus(unittest.TestCase):
    def test_missing_first(self):
        self.assertEqual(practice.publish_status(False, False, True), "missing copy")
        self.assertEqual(practice.publish_status(False, True, False), "missing copy")

    def test_digest_before_conflict(self):
        self.assertEqual(practice.publish_status(True, False, True), "bad digest")
        self.assertEqual(practice.publish_status(True, False, False), "bad digest")

    def test_reserved_and_ready(self):
        self.assertEqual(practice.publish_status(True, True, True), "name taken")
        self.assertEqual(practice.publish_status(True, True, False), "ready")
