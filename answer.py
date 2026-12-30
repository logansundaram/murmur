import subprocess
from pathlib import Path
import os

def answer(question):
    question = question.strip()
    result = subprocess.run([
        "llama-cli",
        "-m",
        Path(os.environ["LLM_MODELS_DIR"]) / "Qwen3.5-4B-UD-Q4_K_XL.gguf",
        "-p",
        question,
        "-st",
        "--reasoning",
        "off",
        "--no-show-timings",
        "--simple-io",
        "--temp", "0",
        "-n", "256"
    ], capture_output=True, text=True, check=True)
    # llama-cli shortens questions over 500 characters when it prints them back
    echo = question if len(question) <= 500 else question[:500] + " ... (truncated)"
    reply = result.stdout.split(f"> {echo}", 1)[1]
    return reply.replace("Exiting...", "").strip()

if __name__ == "__main__":
    print(answer("how to return things from main in python, like a string to be used in a benchmaking function"))