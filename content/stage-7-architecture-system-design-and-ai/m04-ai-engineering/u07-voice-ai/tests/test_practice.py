import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class JoinChunks(unittest.TestCase):
    def test_joins_bytes_and_keeps_input(self):
        chunks = [(0, b"\x00"), (1, b"cd"), (2, b"\xff")]
        self.assertEqual(practice.join_chunks(chunks, 3), b"\x00cd\xff")
        self.assertEqual(chunks, [(0, b"\x00"), (1, b"cd"), (2, b"\xff")])

    def test_empty(self):
        self.assertEqual(practice.join_chunks([], 0), b"")

    def test_wrong_count(self):
        for chunks, count in (([], 1), ([(0, b"x")], 2), ([(0, b"x")], 0)):
            with self.subTest(chunks=chunks, count=count), self.assertRaisesRegex(ValueError, "^broken clip$"):
                practice.join_chunks(chunks, count)

    def test_gap_duplicate_and_wrong_order(self):
        for indexes in ((0, 2), (0, 0), (1, 0), (-1, 0)):
            chunks = [(indexes[0], b"x"), (indexes[1], b"y")]
            with self.subTest(indexes=indexes), self.assertRaisesRegex(ValueError, "^broken clip$"):
                practice.join_chunks(chunks, 2)


class TranscribeClip(unittest.TestCase):
    def test_known_and_unchanged(self):
        transcripts = {b"clip42": "  Hall? ", b"clip64": "Desk?"}
        self.assertEqual(practice.transcribe_clip(b"clip42", transcripts), "  Hall? ")
        self.assertEqual(practice.transcribe_clip(b"clip64", transcripts), "Desk?")
        self.assertEqual(transcripts, {b"clip42": "  Hall? ", b"clip64": "Desk?"})

    def test_empty_and_unknown(self):
        self.assertEqual(practice.transcribe_clip(b"", {b"ping": "hi"}), "")
        self.assertEqual(practice.transcribe_clip(b"ping", {}), "")
        self.assertEqual(practice.transcribe_clip(b"Ping", {b"ping": "hi"}), "")

    def test_known_silence_is_a_fixed_output(self):
        self.assertEqual(practice.transcribe_clip(b"room-noise", {b"room-noise": " "}), " ")


class VoiceTimes(unittest.TestCase):
    def test_nonzero_stages(self):
        self.assertEqual(practice.voice_times(125, 333, 74, 800), (532, 1332))

    def test_empty_playback_and_all_empty(self):
        self.assertEqual(practice.voice_times(21, 5, 6, 0), (32, 32))
        self.assertEqual(practice.voice_times(0, 0, 0, 0), (0, 0))

    def test_playback_can_start_immediately(self):
        self.assertEqual(practice.voice_times(0, 0, 0, 120), (0, 120))


class VoiceTurn(unittest.TestCase):
    def setUp(self):
        self.calls = []
        self.transcript = " Hall way? "
        self.answer = " Turn right. "
        self.fail = False

    def transcribe(self, clip):
        self.calls.append(("STT", clip))
        return self.transcript

    def reply(self, text):
        self.calls.append(("LLM", text))
        return self.answer

    def speak(self, text):
        self.calls.append(("TTS", text))
        if self.fail:
            raise ValueError("speaker busy")
        return b"\x03voice"

    def turn(self, clip):
        return practice.voice_turn(clip, self.transcribe, self.reply, self.speak)

    def test_success_passes_stage_outputs_in_order(self):
        self.assertEqual(self.turn(b"\x00actual"), ("ok", "Hall way?", "Turn right.", b"\x03voice"))
        self.assertEqual(self.calls, [("STT", b"\x00actual"), ("LLM", "Hall way?"), ("TTS", "Turn right.")])

    def test_empty_clip_skips_every_stage(self):
        self.assertEqual(self.turn(b""), ("no_speech", "", "", b""))
        self.assertEqual(self.calls, [])

    def test_blank_transcript_skips_later_stages(self):
        self.transcript = " \t\n"
        self.assertEqual(self.turn(b"noise"), ("no_speech", "", "", b""))
        self.assertEqual(self.calls, [("STT", b"noise")])

    def test_blank_reply_skips_tts(self):
        self.answer = " \n"
        self.assertEqual(self.turn(b"ask"), ("no_reply", "Hall way?", "", b""))
        self.assertEqual(self.calls, [("STT", b"ask"), ("LLM", "Hall way?")])

    def test_tts_failure_keeps_reply(self):
        self.fail = True
        self.assertEqual(self.turn(b"ask"), ("text_only", "Hall way?", "Turn right.", b""))
        self.assertEqual(self.calls, [("STT", b"ask"), ("LLM", "Hall way?"), ("TTS", "Turn right.")])
