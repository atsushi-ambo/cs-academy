import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class RouteHandoff(unittest.TestCase):
    def test_enforces_hops_self_handoff_and_visit_cap(self):
        ok = practice.route_handoff(["triage", "billing"], "reviewer", max_hops=6, max_agent_visits=2)
        self.assertEqual(ok, {"allowed": True, "reason": "ok", "trace": ["triage", "billing", "reviewer"]})

        self_hop = practice.route_handoff(["triage"], "triage")
        self.assertEqual(self_hop, {"allowed": False, "reason": "self_handoff", "trace": ["triage"]})

        visit_cap = practice.route_handoff(["triage", "billing", "triage", "billing"], "triage", max_hops=6, max_agent_visits=2)
        self.assertEqual(visit_cap["allowed"], False)
        self.assertEqual(visit_cap["reason"], "agent_visit_limit")

        hop_cap = practice.route_handoff(["a", "b", "c"], "d", max_hops=3)
        self.assertEqual(hop_cap["allowed"], False)
        self.assertEqual(hop_cap["reason"], "max_hops_exceeded")

    def test_rejects_invalid_handoff_policy(self):
        with self.assertRaisesRegex(ValueError, "^invalid handoff policy$"):
            practice.route_handoff([], "  ")
        with self.assertRaisesRegex(ValueError, "^invalid handoff policy$"):
            practice.route_handoff([], "triage", max_hops=0)


class CompactMemory(unittest.TestCase):
    def test_retains_recent_episodic_and_packs_semantic_within_budget(self):
        episodic = [
            {"id": "e1", "tokens": 40},
            {"id": "e2", "tokens": 30},
            {"id": "e3", "tokens": 25},
        ]
        semantic = [
            {"id": "s1", "tokens": 20},
            {"id": "s2", "tokens": 25},
        ]
        compacted = practice.compact_memory(episodic, semantic, token_budget=90, recent_keep=2)
        self.assertEqual([e["id"] for e in compacted["episodic"]], ["e2", "e3"])
        self.assertEqual([s["id"] for s in compacted["semantic"]], ["s1"])
        self.assertEqual(compacted["used_tokens"], 75)
        self.assertEqual(compacted["dropped_episodic"], 1)

        zero = practice.compact_memory(episodic, semantic, token_budget=20, recent_keep=2)
        self.assertEqual(zero["episodic"], [])
        self.assertEqual([s["id"] for s in zero["semantic"]], ["s1"])

    def test_rejects_invalid_memory_budget(self):
        with self.assertRaisesRegex(ValueError, "^invalid memory budget$"):
            practice.compact_memory([], [], token_budget=-1)
        with self.assertRaisesRegex(ValueError, "^invalid memory budget$"):
            practice.compact_memory([], [], token_budget=10, recent_keep=-1)


class EvaluateHitlGate(unittest.TestCase):
    def test_gates_actions_by_risk_and_approval_state(self):
        self.assertEqual(
            practice.evaluate_hitl_gate({"kind": "read"}),
            {"decision": "execute", "checkpoint_required": False, "reason": "read_only"},
        )
        self.assertEqual(
            practice.evaluate_hitl_gate({"kind": "write", "amount": 50.0}, auto_write_limit=100.0),
            {"decision": "execute", "checkpoint_required": False, "reason": "within_auto_limit"},
        )
        self.assertEqual(
            practice.evaluate_hitl_gate({"kind": "write", "amount": 250.0}, auto_write_limit=100.0),
            {"decision": "pending_approval", "checkpoint_required": True, "reason": "requires_human_approval"},
        )
        self.assertEqual(
            practice.evaluate_hitl_gate({"kind": "delete"}, approval="approved"),
            {"decision": "execute", "checkpoint_required": True, "reason": "human_approved"},
        )
        self.assertEqual(
            practice.evaluate_hitl_gate({"kind": "external_transfer"}, approval="rejected"),
            {"decision": "rejected", "checkpoint_required": True, "reason": "human_rejected"},
        )

    def test_rejects_invalid_gate_input(self):
        with self.assertRaisesRegex(ValueError, "^invalid gate input$"):
            practice.evaluate_hitl_gate({"kind": "read"}, approval="maybe")
        with self.assertRaisesRegex(ValueError, "^invalid gate input$"):
            practice.evaluate_hitl_gate({"kind": "read"}, auto_write_limit=-5.0)
