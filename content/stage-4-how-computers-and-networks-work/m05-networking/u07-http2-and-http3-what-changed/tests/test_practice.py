import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class StreamPieces(unittest.TestCase):
    def test_mixed(self):
        self.assertEqual(
            practice.stream_pieces([("i", "A"), ("m", "B"), ("i", "C")], "i"), ["A", "C"]
        )

    def test_keep_duplicates(self):
        self.assertEqual(
            practice.stream_pieces([("i", "A"), ("i", "A"), ("i", "B")], "i"), ["A", "A", "B"]
        )

    def test_exact_id(self):
        self.assertEqual(practice.stream_pieces([("image2", "A")], "image"), [])

    def test_empty(self):
        self.assertEqual(practice.stream_pieces([], "i"), [])


class TcpVisible(unittest.TestCase):
    def test_unordered_gaps(self):
        self.assertEqual(
            practice.tcp_visible([("i", "A"), ("m", "B"), ("i", "C"), ("m", "D")], [3, 1]),
            [("i", "A")],
        )

    def test_first_gap(self):
        self.assertEqual(practice.tcp_visible([("i", "A"), ("m", "B")], [0]), [])

    def test_no_gap(self):
        self.assertEqual(practice.tcp_visible([("i", "A")], []), [("i", "A")])

    def test_empty(self):
        self.assertEqual(practice.tcp_visible([], []), [])

    def test_no_gap_returns_a_copy(self):
        frames = [("image", "A"), ("menu", "B")]
        visible = practice.tcp_visible(frames, [])
        self.assertEqual(visible, frames)
        self.assertIsNot(visible, frames)


class QuicVisible(unittest.TestCase):
    def test_one_stream_blocked(self):
        self.assertEqual(
            practice.quic_visible([("i", "A"), ("m", "B"), ("i", "C")], [0]), [("m", "B")]
        )

    def test_earlier_piece_safe(self):
        self.assertEqual(
            practice.quic_visible(
                [("i", "A"), ("m", "B"), ("i", "C"), ("m", "D"), ("i", "E")], [2]
            ),
            [("i", "A"), ("m", "B"), ("m", "D")],
        )

    def test_two_streams_blocked(self):
        self.assertEqual(
            practice.quic_visible(
                [("i", "A"), ("m", "B"), ("q", "C"), ("m", "D"), ("i", "E")], [1, 0]
            ),
            [("q", "C")],
        )

    def test_unchanged_without_loss(self):
        self.assertEqual(
            practice.quic_visible([("m", "A"), ("m", "B")], []), [("m", "A"), ("m", "B")]
        )

    def test_empty(self):
        self.assertEqual(practice.quic_visible([], []), [])


if __name__ == "__main__":
    unittest.main()
