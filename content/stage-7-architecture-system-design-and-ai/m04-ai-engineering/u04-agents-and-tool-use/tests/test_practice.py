import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class LookupRoom(unittest.TestCase):
    def test_present_and_unchanged(self):
        rooms = {"studio": "opens at noon", "archive": "closed"}
        self.assertEqual(practice.lookup_room(rooms, "studio"), "opens at noon")
        self.assertEqual(rooms, {"studio": "opens at noon", "archive": "closed"})

    def test_missing_including_case_and_empty_list(self):
        self.assertEqual(practice.lookup_room({"maps": "open"}, "Maps"), "unknown room")
        self.assertEqual(practice.lookup_room({}, "maps"), "unknown room")

    def test_empty_status_is_valid(self):
        self.assertEqual(practice.lookup_room({"maps": ""}, "maps"), "")


class RunTool(unittest.TestCase):
    def test_different_rooms_and_no_edits(self):
        rooms = {"west": "open", "cafe": "closing"}
        self.assertEqual(practice.run_tool(rooms, "lookup_room", "cafe"), "closing")
        self.assertEqual(practice.run_tool(rooms, "lookup_room", " west "), "unknown room")
        self.assertEqual(rooms, {"west": "open", "cafe": "closing"})

    def test_bad_tool_checked_first(self):
        with self.assertRaisesRegex(ValueError, "^unknown tool$"):
            practice.run_tool({}, "close_room", [])

    def test_bad_arguments(self):
        for bad_room in (None, ["west"], 17, {}, "", " \t"):
            with self.subTest(room=bad_room), self.assertRaisesRegex(ValueError, "^invalid room$"):
                practice.run_tool({}, "lookup_room", bad_room)


class MakeObservation(unittest.TestCase):
    def test_copies_fields_exactly(self):
        self.assertEqual(
            practice.make_observation("call-12", "  open at 10  "),
            {"kind": "observation", "id": "call-12", "text": "  open at 10  "},
        )

    def test_separate_observations_can_hold_different_results(self):
        first = practice.make_observation("a", "")
        second = practice.make_observation("b", "closed")
        self.assertEqual(first, {"kind": "observation", "id": "a", "text": ""})
        self.assertEqual(second, {"kind": "observation", "id": "b", "text": "closed"})
        self.assertIsNot(first, second)


class AnswerVisitor(unittest.TestCase):
    def test_two_calls_and_linked_observations(self):
        rooms = {"clocks": "closed", "maps": "open"}
        first = {"kind": "call", "id": "r4", "name": "lookup_room", "room": "clocks"}
        second = {"kind": "call", "id": "r9", "name": "lookup_room", "room": "maps"}
        seen = []

        def model(history):
            seen.append(history[:])
            if len(seen) == 1:
                return first
            if len(seen) == 2:
                return second
            return {"kind": "answer", "text": "Try the map room."}

        self.assertEqual(practice.answer_visitor("Any room open?", rooms, model, 5), "Try the map room.")
        visitor = {"kind": "visitor", "text": "Any room open?"}
        closed = {"kind": "observation", "id": "r4", "text": "closed"}
        opened = {"kind": "observation", "id": "r9", "text": "open"}
        self.assertEqual(seen, [[visitor], [visitor, first, closed], [visitor, first, closed, second, opened]])
        self.assertEqual(rooms, {"clocks": "closed", "maps": "open"})

    def test_invalid_call_stops_and_uses_one_round(self):
        for name, room in (("close_room", "maps"), ("lookup_room", 12)):
            with self.subTest(name=name):
                seen = []

                def model(history):
                    seen.append(history[:])
                    return {"kind": "call", "id": "z", "name": name, "room": room}

                self.assertEqual(practice.answer_visitor("Now?", {}, model, 4), "tool rejected")
                self.assertEqual(seen, [[{"kind": "visitor", "text": "Now?"}]])

    def test_round_limits(self):
        rounds = []

        def model(history):
            rounds.append(len(history))
            return {"kind": "call", "id": "x", "name": "lookup_room", "room": "new"}

        self.assertEqual(practice.answer_visitor("When?", {}, model, 0), "limit reached")
        self.assertEqual(rounds, [])
        self.assertEqual(practice.answer_visitor("When?", {}, model, 2), "limit reached")
        self.assertEqual(rounds, [1, 3])

    def test_immediate_answer(self):
        seen = []

        def model(history):
            seen.append(history[:])
            return {"kind": "answer", "text": "Ask at the desk."}

        self.assertEqual(practice.answer_visitor("Hi", {}, model, 7), "Ask at the desk.")
        self.assertEqual(seen, [[{"kind": "visitor", "text": "Hi"}]])
