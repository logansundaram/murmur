#should take in a .wav file from the /audio_files folder and transcribe it
#should write to the /transcription folder in mardown or text
#use whisper.cli
import subprocess

#whisper tends to hallucinate on silence, need a workaround

def main():
    # loop through all the wav files 
    # loop through all the txt files
    # ./build/bin/whisper-cli -m models/ggml-base.en.bin -f converted_16k.wav -otxt -of output.txt
    # make to writ eto trancriptions
    # use subprocess
    # transcribe any wav files that haven't been converted yet
    pass


if __name__ == "__main__":
    main()