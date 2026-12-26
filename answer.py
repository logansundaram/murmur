import subprocess
from pathlib import Path
import os

def answer(question):
    subprocess.run([
        "llama-cli",
        "-m",
        Path(os.environ["LLM_MODELS_DIR"]) / "Qwen3.5-4B-UD-Q4_K_XL.gguf",
        "-p",
        question,
        "-st",
        "--reasoning",
        "off"
    ])


if __name__ == "__main__":
    answer("what is the capital of france")