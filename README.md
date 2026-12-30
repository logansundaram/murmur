# murmur

Local voice assistant: mic → speech-to-text → LLM, running entirely on your own GPU. No cloud services or accounts.

```
mic ──► record.py ──wav──► transcribe.py ──txt──► answer.py ──► terminal
        sounddevice        whisper.cpp            llama.cpp
```

`main.py` runs the three stages in a loop. Each question is independent; there is no chat history yet.

| Stage | Implementation |
|---|---|
| Record | 16 kHz mono 16-bit WAV; the audio callback feeds a queue that is written to disk on stop |
| Transcribe | `whisper-cli`, `ggml-large-v3-turbo` |
| Answer | `llama-cli`, Qwen3.5-4B (Q4_K_XL), single turn, reasoning off |

Both models are reloaded on every turn.

## Setup

Requires Python 3, a microphone, and CUDA builds of [whisper.cpp](https://github.com/ggml-org/whisper.cpp) and [llama.cpp](https://github.com/ggml-org/llama.cpp).

- `whisper-cli` at `~/tools/whisper.cpp/build/bin/whisper-cli`
- `llama-cli` on `PATH`
- `$AUDIO_MODELS_DIR/ggml-large-v3-turbo.bin`
- `$LLM_MODELS_DIR/Qwen3.5-4B-UD-Q4_K_XL.gguf`

```bash
python -m venv .venv
.venv/bin/pip install sounddevice soundfile numpy
```

## Run

From the repo root:

```bash
.venv/bin/python main.py
```

Press Enter to start recording, Enter again to stop, and Ctrl+C to quit. Recordings are saved to `audio_files/` and transcripts to `transcriptions/`; git ignores both.

## Benchmark audio

`benchmarks/control_audio_files/` holds 22 spoken questions, two from each of 11 regional English accents, with reference transcripts in `transcripts.csv`.

Source: [SD-QA](https://github.com/ffaisal93/SD-QA), via the `sd-qa` subset of [VoiceBench](https://huggingface.co/datasets/hlt-lab/voicebench) (Apache 2.0).

## Roadmap

- [x] Record → transcribe → answer loop
- [ ] Latency benchmark: end of speech to first token
- [ ] Persistent `whisper-server` and `llama-server`
- [ ] Chat history
- [ ] Tools: `search_notes`, `save_note`, `start_timer`
- [ ] PDM decimator: numpy golden model, then SystemVerilog
- [ ] ESP32-S3 pocket recorder as an audio source
