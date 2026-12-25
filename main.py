import io
import queue

import numpy as np
import requests
import sounddevice as sd
import soundfile as sf

FS = 16000            # whisper's sample rate
BLOCK = 1600          # samples per callback = 0.1 s
SILENCE_RMS = 0.01    # below this a block counts as quiet; tune it for your mic
PAUSE_BLOCKS = 6      # 0.6 s of quiet ends a phrase
MAX_BLOCKS = 150      # send anyway after 15 s of nonstop talking
URL = "http://127.0.0.1:8178/inference"   # whisper-server

blocks = queue.Queue()


def callback(indata, frames, time, status):
    # Runs on sounddevice's audio thread for every block: keep it fast.
    blocks.put(indata[:, 0].copy())   # copy: sounddevice reuses this buffer


def transcribe(audio):
    wav = io.BytesIO()
    sf.write(wav, audio, FS, format="WAV")   # encode in memory, no file on disk
    wav.seek(0)
    r = requests.post(URL, files={"file": ("chunk.wav", wav, "audio/wav")},
                      data={"response_format": "json"})
    r.raise_for_status()
    return r.json()["text"].strip()


def main():
    phrase, quiet = [], 0
    with sd.InputStream(samplerate=FS, channels=1, dtype="float32",
                        blocksize=BLOCK, callback=callback):
        print("Listening... Ctrl+C to stop")
        while True:
            block = blocks.get()
            rms = np.sqrt(np.mean(block ** 2))
            if rms > SILENCE_RMS:
                phrase.append(block)
                quiet = 0
            elif phrase:
                phrase.append(block)
                quiet += 1
            if phrase and (quiet >= PAUSE_BLOCKS or len(phrase) >= MAX_BLOCKS):
                print(transcribe(np.concatenate(phrase)))
                phrase, quiet = [], 0


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
