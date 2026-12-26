#should take in a .wav file from the /audio_files folder and transcribe it
#should write to the /transcription folder in mardown or text
#use whisper.cli
import os
import subprocess
from pathlib import Path
# need to learn how to use pathlib

wav_folder = Path(__file__).parent / "audio_files"
txt_folder = Path(__file__).parent / "transcriptions"

#whisper tends to hallucinate on silence, need a workaround

def transcribe():
    # loop through all the wav files 
    for wav in wav_folder.glob("*.wav"):
        print(wav.name)
        text_file = txt_folder / (wav.stem + ".txt")
        print(text_file)
        if text_file.is_file():
            print("match")
        else:
            #need to transcribe
            subprocess.run([
                Path.home() / "tools/whisper.cpp/build/bin/whisper-cli",
                "-m", Path(os.environ["AUDIO_MODELS_DIR"]) / "ggml-large-v3-turbo.bin",
                "-f", wav,
                "-otxt",
                "-of", txt_folder / wav.stem,
            ], check=True)
    # loop through all the txt files
    # ./build/bin/whisper-cli -m models/ggml-base.en.bin -f converted_16k.wav -otxt -of output.txt
    # make to writ eto trancriptions
    # use subprocess
    # transcribe any wav files that haven't been converted yet
    pass

def transcribe(wav_filename):
    # fix this function to only transcribe the filename passed into it
    subprocess.run([
        Path.home() / "tools/whisper.cpp/build/bin/whisper-cli",
        "-m", Path(os.environ["AUDIO_MODELS_DIR"]) / "ggml-large-v3-turbo.bin",
        "-f", wav_filename,
        "-otxt",
        "-of", txt_folder / Path(wav_filename).stem,
    ], check=True)
    return wav_filename

if __name__ == "__main__":
    transcribe()