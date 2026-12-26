from pathlib import Path
from datetime import datetime
from main import main

benchmark_folder = Path(__file__) / "benchmarks"

# benchmarking script to measure the end to end latency
def benchmark():
    with open("benchmark.txt", "w") as file:
        before = datetime.now
        print(before)
        main()
        after = datetime.now
        print(after)
        file.write(f"Latency: {before - after}")
        #need to have a folder pointing to the wav file
        #need to print the transcription, should just pass it from main
        #need to print the llm repsponse, also return it from main
        #maybe usage metrics?
        #tokens/second?
        #gpu/mem usage?



if __name__ == "__main__":
    benchmark()