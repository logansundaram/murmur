import sounddevice as sd
import queue
from datetime import datetime


FS = 16000
DURATION = 5

# need to use callback and a queue, not sd.rec. research whyi 

def callback(indata, outdata, frames, time, status):
    if status:
        print(status)
    outdata[:] = indata


def main():
    # myrecording = sd.rec(int(DURATION * FS), samplerate=FS, channels=1)
    with sd.InputStream(channels=1, samplerate=FS, callback=callback):
        sd.sleep(int(DURATION * 1000))


if __name__ == "__main__":
    main()