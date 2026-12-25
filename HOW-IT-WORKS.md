# How murmur works

```
voice → mic → Windows → WSL (PulseAudio) → Python script → HTTP → whisper-server → GPU → text
```

## 1. Sound becomes numbers
The mic turns air vibrations into a voltage, and the sound chip measures that voltage thousands of times a second. In Python, audio is just a long array of decimals between -1 and 1. One second at 16 kHz, the rate Whisper uses, is 16,000 numbers.

## 2. Windows hands the mic to Linux
WSL is a virtual machine with no direct access to sound hardware. Windows passes the mic audio in over a Remote Desktop audio channel to a PulseAudio sound server inside WSL. That's why your devices are called `RDPSource`, and why the mic gives pure zeros if Windows blocks microphone access. PulseAudio also converts the mic's 44.1 kHz down to the 16 kHz the script asks for.

## 3. The script listens and cuts phrases
- **sounddevice** wraps PortAudio, a C library that talks to PulseAudio.
- PortAudio runs your `callback` on its own thread every 0.1 s with a new block of audio. The callback only drops the block into a queue, so it never holds up recording.
- The main loop takes blocks from the queue and measures their volume (RMS). When you talk, it collects blocks. After 0.6 s of quiet, it sends the phrase off to be transcribed.
- While that runs, recording continues in the background, so nothing is lost.

## 4. The phrase goes to the server
The phrase is packed into a WAV file in memory and uploaded with an HTTP request to `whisper-server` on your own machine. The server loads the 1.6 GB model onto the GPU **once** at startup (about 1.4 s), so each phrase only pays for the transcription itself.

## 5. Whisper turns audio into text
1. **Spectrogram (CPU, ~30 ms):** the audio becomes a picture of which pitches are present over time.
2. **Encoder (GPU, ~400 ms):** a 32-layer neural network reads that picture and works out what sounds were made, using the surrounding context.
3. **Decoder (GPU, ~2 ms per word piece):** a small 4-layer language model writes the text one piece at a time, looking back at the audio as it goes. "Turbo" means this part was cut from 32 layers to 4, which makes it much faster.

Whisper was trained on millions of hours of internet audio with subtitles. That's why it handles accents and noise well, and also why it sometimes invents "Thanks for watching!" on silence. The volume threshold helps avoid that by never sending silence.

## 6. Where the time goes
| Step | Time |
|---|---|
| Waiting for your pause | 0.6 s |
| Upload + spectrogram | ~0.03 s |
| GPU encoder | ~0.4 s |
| GPU decoder | ~0.01–0.3 s, depending on how much you said |

So text appears about **1 second after you stop talking**.

The encoder always processes a full 30-second window, padding short phrases with silence. A 2-second phrase therefore costs about as much GPU time as a 30-second one.

## 7. Hardware
- **GPU (RTX 5070):** runs the neural network. It's built for the huge numbers of multiplications the model needs. Whisper uses about 2 GB of its 12 GB, leaving room for a llama model at the same time.
- **CPU:** recording, your Python loop, the HTTP request, the spectrogram, and turning the model's output back into text.

## 8. How main.py works, and why it's written that way

The script has three parts: settings at the top, a **callback** that records, and a **main loop** that decides what to send. Each choice below and the reason for it:

**Settings live at the top** (`FS`, `BLOCK`, `SILENCE_RMS`, ...).
Everything you might tune is in one place, so you never have to dig through the logic to change it.

**It records at 16 kHz.**
That's the rate Whisper works at. Recording at it directly means no conversion step later.

**It uses a callback and a queue, not `stream.read()`.**
`stream.read()` stops the program until audio arrives, so while Whisper is transcribing, nothing would be recorded. With a callback, recording keeps running on its own thread no matter what the main loop is doing. The queue passes blocks from that thread to the main loop.

**The callback does almost nothing.**
It only copies the block into the queue. If it took longer than 0.1 s, the audio system would drop samples. Slow work like transcription belongs in the main loop.

**It copies each block (`.copy()`).**
sounddevice reuses the same memory for every block. Without a copy, every item in the queue would end up holding the latest audio.

**It works in 0.1-second blocks.**
That's small enough to notice a pause quickly, and large enough that Python isn't called hundreds of times a second.

**It detects speech by volume (RMS).**
It's the simplest thing that works: one line of math and no extra model. The downside is that loud background noise counts as speech. A real voice detector (VAD) is the upgrade.

**An empty list means no phrase yet.**
The first loud block is appended to the empty `phrase` list, and that starts a phrase. Quiet blocks are **dropped** before a phrase starts, because they're just room noise. They're **kept** once a phrase has started, so the gaps between words stay in the audio.

**It waits for 0.6 s of quiet before sending.**
Shorter and it would cut you off between words. Longer and you'd wait longer for text. 0.6 s is a middle ground.

**It caps a phrase at 15 s.**
If you never pause, you still get text, and the chunk stays well under Whisper's 30-second window.

**It builds the WAV in memory (`BytesIO`).**
The server expects a file upload, but there's no reason to write files to disk and clean them up afterwards.

**It sends the audio to a server instead of loading the model in the script.**
The model loads onto the GPU once and stays there. The script stays small, plain Python, and starts instantly. The server uses your CUDA build of whisper.cpp.

**It fails loudly (`raise_for_status()`).**
If the server returns an error, you see it, instead of getting a blank or confusing transcript.

**It handles Ctrl+C quietly.**
Catching `KeyboardInterrupt` ends the program without a traceback, and the `with` block makes sure the mic is closed.

**Known gap:** the quiet start of a word (like the "h" in "hello") can fall below the threshold and get cut off. A short "pre-roll", keeping the last couple of quiet blocks and adding them to the front of each phrase, would fix it.

## Knobs worth knowing
- `SILENCE_RMS`: raise it if background noise triggers transcriptions; lower it if quiet speech is missed.
- `PAUSE_BLOCKS`: longer means fewer mid-sentence cuts, but slower replies.
- Server `--vad`: a real voice detector instead of a simple volume check.
