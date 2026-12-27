from pathlib import Path
from time import perf_counter
from transcribe import transcribe
from record import record
from answer import answer

txt_folder = Path(__file__).parent / "transcriptions"


def controlled_run():
    #need to record one .wav, and then normalize from there
    wav_filename = record()
    txt_filename = transcribe(wav_filename)
    
    with open(txt_folder / (Path(txt_filename).stem + ".txt"), "r", encoding="utf-8") as file:
        llm_question = file.read()
        print(llm_question)
    answer(llm_question)


benchmark_file = Path(__file__).parent / "benchmarks" / "benchmarks.txt"

# benchmarking script to measure the end to end latency
# creates the script but does not successfully write to it proerply
def benchmark():
        start = perf_counter()
        controlled_run()
        end = perf_counter()
        with open(benchmark_file, "w", encoding="utf-8") as file:
            file.write(f"Latency:{end-start}")
        #need to have a folder pointing to the wav file
        #need to print the transcription, should just pass it from main
        #need to print the llm repsponse, also return it from main
        #maybe usage metrics?
        #tokens/second?
        #gpu/mem usage?



if __name__ == "__main__":
    benchmark()