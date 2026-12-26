#high level script that goes in a loop
# ask -> that is then recorded -> then it is transcribed -> then fed to llm -> repeat
from record import record
from transcribe import transcribe
from answer import answer
from pathlib import Path

txt_folder = Path(__file__).parent / "transcriptions"

def main():
    while True:
        wav_filename = record()
        txt_filename = transcribe(wav_filename)
        
        with open(txt_folder / (Path(txt_filename).stem + ".txt"), "r", encoding="utf-8") as file:
            llm_question = file.read()
            print(llm_question)
        answer(llm_question)



if __name__ == "__main__":
    main()