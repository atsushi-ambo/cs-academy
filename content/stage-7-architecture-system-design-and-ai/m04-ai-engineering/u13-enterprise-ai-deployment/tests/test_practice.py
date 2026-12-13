import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class AuthorizeRequest(unittest.TestCase):
    def test_enforces_tenant_isolation_and_rbac(self):
        perms = {"viewer": ["read"], "admin": ["read", "write", "delete"]}
        self.assertEqual(
            practice.authorize_request({"tenant": "acme", "role": "admin"}, "acme", "delete", perms),
            (True, "allowed"),
        )
        self.assertEqual(
            practice.authorize_request({"tenant": "acme", "role": "admin"}, "globex", "read", perms),
            (False, "tenant_mismatch"),
        )
        self.assertEqual(
            practice.authorize_request({"tenant": "acme", "role": "viewer"}, "acme", "write", perms),
            (False, "forbidden_action"),
        )
        self.assertEqual(
            practice.authorize_request({"tenant": "acme", "role": "ghost"}, "acme", "read", perms),
            (False, "unknown_role"),
        )


class AuditChain(unittest.TestCase):
    def test_verifies_valid_chain_and_detects_tampering_or_deletion(self):
        import hashlib
        import json

        def make_record(prev_hash, entry):
            payload = json.dumps(entry, sort_keys=True, separators=(",", ":"))
            digest = hashlib.sha256((prev_hash + payload).encode("utf-8")).hexdigest()
            return {"entry": dict(entry), "prev_hash": prev_hash, "hash": digest}

        self.assertTrue(practice.verify_audit_chain([]))
        r1 = make_record("GENESIS", {"actor": "u1", "action": "read"})
        r2 = make_record(r1["hash"], {"actor": "u2", "action": "write"})
        self.assertTrue(practice.verify_audit_chain([r1, r2]))

        tampered = [dict(r1, entry={"actor": "u1", "action": "delete"}), dict(r2)]
        self.assertFalse(practice.verify_audit_chain(tampered))
        self.assertFalse(practice.verify_audit_chain([r2]))


class EvaluateSlo(unittest.TestCase):
    def test_computes_availability_p95_and_budget(self):
        latencies = [i * 50 for i in range(1, 21)]
        res = practice.evaluate_slo(latencies, errors=5, total_requests=1000, slo_target=0.99, p95_limit_ms=1000)
        self.assertAlmostEqual(res["availability"], 0.995, places=6)
        self.assertEqual(res["p95_ms"], 950)
        self.assertAlmostEqual(res["error_budget_remaining"], 0.005, places=6)
        self.assertTrue(res["within_slo"])

        breached = practice.evaluate_slo([200, 1500], errors=20, total_requests=1000, slo_target=0.99, p95_limit_ms=1000)
        self.assertEqual(breached["error_budget_remaining"], 0.0)
        self.assertFalse(breached["within_slo"])

    def test_invalid_inputs_raise(self):
        bad_cases = (
            ([], 0, 10, 0.99, 1000),
            ([100], 0, 0, 0.99, 1000),
            ([100], -1, 10, 0.99, 1000),
            ([100], 11, 10, 0.99, 1000),
            ([100], 0, 10, 0.0, 1000),
            ([100], 0, 10, 1.5, 1000),
        )
        for args in bad_cases:
            with self.subTest(args=args):
                with self.assertRaisesRegex(ValueError, "^invalid slo inputs$"):
                    practice.evaluate_slo(*args)
