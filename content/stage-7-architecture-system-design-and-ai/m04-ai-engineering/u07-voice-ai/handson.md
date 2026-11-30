# Hands-on · make and inspect a voice turn

This is optional. Use a Mac with `say`, `afplay`, and FFmpeg tools. Use only the made-up sentence below.
The commands make files in a new temporary folder. They need no microphone.

```sh
voice_demo_dir=$(mktemp -d) && cd "$voice_demo_dir" && pwd
```

Continue only after setup prints the scratch folder path. Use the same terminal for the rest of the demo.

```sh
test -n "${voice_demo_dir:-}" && cd "$voice_demo_dir" &&
  say -o question.aiff "Where is the lift?" &&
  ffmpeg -v error -i question.aiff -ac 1 -ar 16000 -c:a pcm_s16le question.wav &&
  ffprobe -v error -select_streams a:0 -show_entries stream=sample_rate,channels -of csv=p=0 question.wav
```

Expect `16000,1`. The sound has 16,000 measurements per second and one channel.
Change `-ar 16000` to `-ar 8000` and write to `compare.wav` instead.
Point the same probe at `compare.wav`. Expect `8000,1`. Keep `question.wav` for the next stage.

If you have `whisper-cli` and a local English Whisper model, run the next block.
Replace the model path with your own. Read the transcript and check that it asks about the lift.

```sh
test -n "${voice_demo_dir:-}" && cd "$voice_demo_dir" &&
  whisper-cli -m /path/to/ggml-base.en.bin -f question.wav -otxt -of transcript &&
  cat transcript.txt
```

If you also have Ollama and a local text model, replace `YOUR_LOCAL_MODEL` with a name from `ollama ls`.
Give the model a made-up fact for this demo. Check its reply before turning it into sound.

```sh
test -n "${voice_demo_dir:-}" && cd "$voice_demo_dir" &&
  transcript=$(cat transcript.txt) &&
  ollama run YOUR_LOCAL_MODEL "The lift is next to the desk. Answer this question: $transcript" > reply.txt &&
  cat reply.txt
```

Read the printed reply. If it points to the desk and you are happy with the words, run the playback block.

```sh
test -n "${voice_demo_dir:-}" && cd "$voice_demo_dir" &&
  say -f reply.txt -o reply.aiff &&
  afplay reply.aiff
```

For a speech-only check, use the expected reply.

```sh
test -n "${voice_demo_dir:-}" && cd "$voice_demo_dir" &&
  printf '%s\n' 'The lift is next to the desk.' > expected.txt &&
  say -f expected.txt -o expected.aiff &&
  afplay expected.aiff
```

- [ ] Compare the two format lines.
- [ ] Hear your synthetic reply, or check each file if playback is unavailable.
- [ ] If you tried the full chain, record the transcript and reply in a scratch learning log.
