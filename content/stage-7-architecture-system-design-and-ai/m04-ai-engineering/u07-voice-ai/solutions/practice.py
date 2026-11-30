def join_chunks(chunks, expected_count):
    if len(chunks) != expected_count:
        raise ValueError("broken clip")
    parts = []
    for index, data in chunks:
        if index != len(parts):
            raise ValueError("broken clip")
        parts.append(data)
    return b"".join(parts)


def transcribe_clip(clip, transcripts):
    return transcripts.get(clip, "")


def voice_times(stt_ms, llm_ms, tts_ms, playback_ms):
    start_ms = stt_ms + llm_ms + tts_ms
    return start_ms, start_ms + playback_ms


def voice_turn(clip, transcribe, reply, speak):
    if not clip:
        return "no_speech", "", "", b""
    transcript = transcribe(clip).strip()
    if not transcript:
        return "no_speech", "", "", b""
    reply_text = reply(transcript).strip()
    if not reply_text:
        return "no_reply", transcript, "", b""
    try:
        audio = speak(reply_text)
    except ValueError:
        return "text_only", transcript, reply_text, b""
    return "ok", transcript, reply_text, audio
