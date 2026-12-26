import sounddevice as sd
import soundfile as sf
import queue
from datetime import datetime
from pathlib import Path

# saves audio into a .wav format, using sd.write
# should switch to a button activation, while button is held down, record.
FS = 16000

audio_queue = queue.Queue()

# need to use callback and a queue, not sd.rec. research why
def callback(indata, frames, time, status):
    if status:
        print(status)
        #why indata.copy
        # threadsafe queue
    audio_queue.put(indata.copy())

# need to fix the path
# also need to loop to allow multiple recordings maybe? depends on the high level script
def record():
    now = datetime.now()
    filename = "audio_files/" + "".join(str(now).split(" ")) + ".wav"
    filename = filename.replace(":", "")
    #siwtch to the input pattern
    input("enter to start recording")
    with sf.SoundFile(filename, mode="w", samplerate=FS, channels=1, subtype="PCM_16") as file:
        with sd.InputStream(channels=1, samplerate=FS, callback=callback):
            input("enter to stop recording")
        while not audio_queue.empty():
            file.write(audio_queue.get())
    return filename

if __name__ == "__main__":
    record()