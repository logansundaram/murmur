from pathlib import Path
from time import perf_counter
from transcribe import transcribe
from record import record
from answer import answer
from datetime import datetime
from main import start_servers, kill_servers

txt_folder = Path(__file__).parent / "transcriptions"


def controlled_run(wav_filename):
    #need to record one .wav, and then normalize from there
    start = perf_counter()
    txt_filename = transcribe(wav_filename)
    transcribe_time = perf_counter() - start
    
    with open(txt_folder / (Path(txt_filename).stem + ".txt"), "r", encoding="utf-8") as file:
        llm_question = file.read()
    start = perf_counter()
    llm_response = answer(llm_question)
    answer_time = perf_counter() - start
    return [llm_question, llm_response, transcribe_time, answer_time]

# benchmarking script to measure the end to end latency
# creates the script but does not successfully write to it proerply
def benchmark():
        # change the name of the file so it's the
        start_servers()
        now = datetime.now()
        benchmark_file = Path(__file__).parent / "benchmarks" / "benchmark_results" / ("".join(str(now).split(" ")).replace(":", "") + "_benchmark.txt")
        wav_files = sorted((Path(__file__).parent / "benchmarks" / "control_audio_files").glob("*.wav"))
        for wav in wav_files:
            start = perf_counter()
            [llm_question, llm_response, transcribe_time, answer_time] = controlled_run(wav)
            end = perf_counter()
            with open(benchmark_file, "a", encoding="utf-8") as file:
                file.write(f"WAV file: {wav}\n")
                file.write(f"Latency:{end-start}\n")
                file.write(f"Transcribe time:{transcribe_time}\n")
                file.write(f"Answer time:{answer_time}\n")
                file.write(f"Transcribed queastion:{llm_question}")
                file.write(f"LLM Response: {llm_response}\n")
                file.write("\n")
                #tokens/second?
                #gpu/mem usage?
                #prefill/decode/transcibe time needs to be distinguished
        kill_servers()

if __name__ == "__main__":
    benchmark()