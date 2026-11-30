# Voice AI: speech-to-text, LLM, and text-to-speech in one app

## Why this matters

A volunteer can ask for directions while carrying a box. The app needs to hear the question and speak a reply.
Each stage can be tested on its own. A text reply can still help if audio fails.

## How the pieces connect

```text
clip -> STT -> transcript -> LLM -> reply text -> TTS -> audio
                                        |
                                        +-> show on screen
```

STT turns audio into text. The LLM reads the text and writes an answer.
The app can show that answer. TTS turns the same answer into sound.

## Example

Our fake stages use dictionaries. Each stage reads the last stage's result.

```python
clips = {b"lift": "Where is the lift?"}
replies = {"Where is the lift?": "Next to the desk."}
voices = {"Next to the desk.": b"sound"}
text = clips[b"lift"]
reply = replies[text]
print(reply)
print(voices[reply])
```

The output is `Next to the desk.` and `b'sound'` on separate lines.

## Common mistakes

- A non-empty audio clip can give a blank transcript. Skip the model when there is no text.
- Send the reply to TTS. The transcript holds the question.
- If TTS fails, keep the text already written.

## At work

A voice interface for support can test each stage with short synthetic clips.
Measure the wait before sound starts. The time for full playback usually is longer.

## Summary

Keep audio and text separate. Pass each stage's output to the next. Keep the reply on screen if sound fails.

### Model answer

Speech-to-text changes the clip into words. The LLM makes a reply from those words. Text-to-speech turns that reply into sound. If it fails, the app still shows the reply text.
