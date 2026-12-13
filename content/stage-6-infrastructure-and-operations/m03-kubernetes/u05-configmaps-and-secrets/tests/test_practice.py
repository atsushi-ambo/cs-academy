import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class DecodeSecretData(unittest.TestCase):
    def test_decodes_values_without_mutating(self):
        encoded = {"USER": "YWRtaW4=", "PASS": "c2VjcmV0"}
        self.assertEqual(practice.decode_secret_data(encoded), {"USER": "admin", "PASS": "secret"})
        self.assertEqual(encoded, {"USER": "YWRtaW4=", "PASS": "c2VjcmV0"})

    def test_empty(self):
        self.assertEqual(practice.decode_secret_data({}), {})


class MergeEnvSources(unittest.TestCase):
    def test_precedence_and_immutability(self):
        cm = {"A": "1", "B": "2"}
        sec = {"B": "20", "C": "3"}
        over = {"C": "30", "D": "4"}
        self.assertEqual(
            practice.merge_env_sources(cm, sec, over),
            {"A": "1", "B": "20", "C": "30", "D": "4"},
        )
        self.assertEqual(cm, {"A": "1", "B": "2"})
        self.assertEqual(sec, {"B": "20", "C": "3"})
        self.assertEqual(over, {"C": "30", "D": "4"})


class RedactEnv(unittest.TestCase):
    def test_redacts_secret_keys_only(self):
        env = {"LOG_LEVEL": "info", "DB_PASS": "s3cr3t", "API_KEY": "tok"}
        res = practice.redact_env(env, ["DB_PASS", "API_KEY"])
        self.assertEqual(res, {"LOG_LEVEL": "info", "DB_PASS": "[REDACTED]", "API_KEY": "[REDACTED]"})
        self.assertEqual(env["DB_PASS"], "s3cr3t")

    def test_no_matching_secrets(self):
        self.assertEqual(practice.redact_env({"PORT": "8080"}, ["TOKEN"]), {"PORT": "8080"})
