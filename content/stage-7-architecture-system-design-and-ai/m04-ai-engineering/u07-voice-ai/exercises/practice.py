def join_chunks(chunks, expected_count):
    raise NotImplementedError


def transcribe_clip(clip, transcripts):
    raise NotImplementedError


def voice_times(stt_ms, llm_ms, tts_ms, playback_ms):
    raise NotImplementedError


def voice_turn(clip, transcribe, reply, speak):
    raise NotImplementedError
