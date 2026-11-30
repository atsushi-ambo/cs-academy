import runpy
import unittest
from collections import deque
from typing import get_args, get_origin, get_type_hints
from unittest.mock import patch

from pathlib import Path
from types import SimpleNamespace

source = Path(__file__).resolve().parents[1] / "exercises" / "practice.py"
practice = SimpleNamespace(**runpy.run_path(str(source)))


class LastOr(unittest.TestCase):
    def test_values_and_no_mutation(self):
        items = ["web", ""]
        self.assertEqual(practice.last_or(items, "none"), "")
        self.assertEqual(items, ["web", ""])
        self.assertEqual(practice.last_or([], 6), 6)

    def test_type_variable_ties_arguments_and_result(self):
        hints = get_type_hints(practice.last_or)
        item_type, = get_args(hints["items"])
        self.assertIs(get_origin(hints["items"]), list)
        self.assertIs(item_type, practice.T)
        self.assertIs(hints["fallback"], item_type)
        self.assertIs(hints["return"], item_type)


class SlotTests(unittest.TestCase):
    def test_replace_and_independent_values(self):
        left = practice.Slot[int](8)
        right = practice.Slot[str]("db")
        self.assertIsNone(left.replace(0))
        self.assertEqual(left.get(), 0)
        self.assertEqual(right.get(), "db")

    def test_methods_share_class_type_parameter(self):
        slot = practice.Slot
        self.assertEqual(slot.__parameters__, (practice.T,))
        self.assertIs(get_type_hints(slot.__init__)["value"], practice.T)
        self.assertIs(get_type_hints(slot.get)["return"], practice.T)
        replace_hints = get_type_hints(slot.replace)
        self.assertIs(replace_hints["value"], practice.T)
        self.assertIs(replace_hints.get("return"), type(None))


class WorkQueueTests(unittest.TestCase):
    def test_order_and_empty(self):
        jobs = practice.WorkQueue[int]()
        self.assertIsNone(jobs.take())
        for value in [0, 5, 5]:
            self.assertIsNone(jobs.add(value))
        self.assertEqual([jobs.take(), jobs.take(), jobs.take()], [0, 5, 5])
        self.assertIsNone(jobs.take())

    def test_isolation_and_type_link(self):
        left = practice.WorkQueue[str]()
        right = practice.WorkQueue[int]()
        left.add("")
        self.assertIsNone(right.take())
        self.assertEqual(left.take(), "")
        add_hints = get_type_hints(practice.WorkQueue.add)
        self.assertIs(add_hints["item"], practice.T)
        self.assertIs(add_hints.get("return"), type(None))
        self.assertEqual(
            set(get_args(get_type_hints(practice.WorkQueue.take)["return"])),
            {practice.T, type(None)},
        )

    def test_each_queue_stores_items_in_its_own_deque(self):
        created = []

        class RecordingDeque(deque):
            def __init__(self, *args, **kwargs):
                super().__init__(*args, **kwargs)
                created.append(self)

        with patch("collections.deque", RecordingDeque):
            queue_type = runpy.run_path(str(source))["WorkQueue"]
            left = queue_type()
            right = queue_type()
            self.assertEqual(len(created), 2)
            left.add("db")
            left.add("web")
            right.add("edge")
            self.assertEqual([list(items) for items in created], [["db", "web"], ["edge"]])
            self.assertEqual(left.take(), "db")
            self.assertEqual(right.take(), "edge")
            self.assertEqual([list(items) for items in created], [["web"], []])
