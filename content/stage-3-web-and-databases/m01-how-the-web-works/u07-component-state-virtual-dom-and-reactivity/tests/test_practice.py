import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class DiffVdom(unittest.TestCase):
    def test_both_none_and_create_remove(self):
        self.assertEqual(practice.diff_vdom(None, None), {"type": "NONE"})
        node = {"tag": "div", "props": {"id": "app"}, "text": "hi"}
        self.assertEqual(practice.diff_vdom(None, node), {"type": "CREATE", "node": node})
        self.assertEqual(practice.diff_vdom(node, None), {"type": "REMOVE"})

    def test_replace_on_different_tag(self):
        old_node = {"tag": "span", "props": {"class": "a"}, "text": "ok"}
        new_node = {"tag": "button", "props": {"class": "a"}, "text": "ok"}
        self.assertEqual(practice.diff_vdom(old_node, new_node), {"type": "REPLACE", "node": new_node})

    def test_no_changes_returns_none_patch(self):
        old_node = {"tag": "p", "props": {"id": "bio", "role": "text"}, "text": "hello"}
        new_node = {"tag": "p", "props": {"id": "bio", "role": "text"}, "text": "hello"}
        self.assertEqual(practice.diff_vdom(old_node, new_node), {"type": "NONE"})

    def test_update_props_added_changed_removed_and_text(self):
        old_node = {"tag": "input", "props": {"type": "text", "disabled": True, "old": "x"}, "text": "a"}
        new_node = {"tag": "input", "props": {"type": "text", "disabled": False, "placeholder": "name"}, "text": "b"}
        self.assertEqual(
            practice.diff_vdom(old_node, new_node),
            {
                "type": "UPDATE",
                "props": {"disabled": False, "placeholder": "name", "old": None},
                "text_changed": True,
            },
        )

    def test_update_text_only_and_missing_defaults(self):
        old_node = {"tag": "h1"}
        new_node = {"tag": "h1", "text": "Title"}
        self.assertEqual(
            practice.diff_vdom(old_node, new_node),
            {"type": "UPDATE", "props": {}, "text_changed": True},
        )
        old_node2 = {"tag": "h1", "props": {"class": "big"}, "text": ""}
        new_node2 = {"tag": "h1", "props": {"class": "big"}}
        self.assertEqual(practice.diff_vdom(old_node2, new_node2), {"type": "NONE"})


class ReconcileKeyedList(unittest.TestCase):
    def test_add_remove_and_reorder(self):
        result = practice.reconcile_keyed_list(["a", "b", "c", "d"], ["c", "e", "a", "f"])
        self.assertEqual(
            result,
            {
                "added": ["e", "f"],
                "removed": ["b", "d"],
                "reused": ["c", "a"],
            },
        )

    def test_empty_lists(self):
        self.assertEqual(
            practice.reconcile_keyed_list([], ["k1", "k2"]),
            {"added": ["k1", "k2"], "removed": [], "reused": []},
        )
        self.assertEqual(
            practice.reconcile_keyed_list(["k1", "k2"], []),
            {"added": [], "removed": ["k1", "k2"], "reused": []},
        )
        self.assertEqual(
            practice.reconcile_keyed_list([], []),
            {"added": [], "removed": [], "reused": []},
        )

    def test_no_overlap_and_full_overlap(self):
        self.assertEqual(
            practice.reconcile_keyed_list(["x", "y"], ["y", "x"]),
            {"added": [], "removed": [], "reused": ["y", "x"]},
        )
        self.assertEqual(
            practice.reconcile_keyed_list(["x", "y"], ["z", "w"]),
            {"added": ["z", "w"], "removed": ["x", "y"], "reused": []},
        )


class ComputeReactiveOrder(unittest.TestCase):
    def test_diamond_graph_glitch_free(self):
        # Classic diamond: a -> b, a -> c, b -> d, c -> d
        deps = {"a": ["b", "c"], "b": ["d"], "c": ["d"], "d": []}
        self.assertEqual(practice.compute_reactive_order(deps, ["a"]), ["a", "b", "c", "d"])

    def test_lexicographic_tie_breaking(self):
        deps = {"r": ["z", "m", "b"], "m": ["a"], "z": ["y"], "b": [], "a": [], "y": []}
        # After r, ready heap has [b, m, z] -> pop b; pop m (unlocks a) -> pop a; pop z (unlocks y) -> pop y
        self.assertEqual(
            practice.compute_reactive_order(deps, ["r"]),
            ["r", "b", "m", "a", "z", "y"],
        )

    def test_subset_reachable_and_duplicate_inputs(self):
        deps = {
            "a": ["c", "c"],
            "b": ["c"],
            "c": ["d"],
            "x": ["y"],
            "y": ["x"],  # unreachable cycle must NOT raise
        }
        self.assertEqual(practice.compute_reactive_order(deps, ["a", "a"]), ["a", "c", "d"])
        self.assertEqual(practice.compute_reactive_order(deps, []), [])

    def test_cycle_raises_value_error(self):
        deps = {"a": ["b"], "b": ["c"], "c": ["b"]}
        with self.assertRaises(ValueError):
            practice.compute_reactive_order(deps, ["a"])

    def test_root_in_cycle_raises_value_error(self):
        deps = {"a": ["b"], "b": ["a"]}
        with self.assertRaises(ValueError):
            practice.compute_reactive_order(deps, ["a"])


if __name__ == "__main__":
    unittest.main()
