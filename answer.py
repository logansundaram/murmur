import subprocess
from pathlib import Path
import os

def main():
    test_question = "What is the capital of france?"
    subprocess.run([
        "llama-cli",
        "-m",
        Path(os.environ["LLM_MODELS_DIR"]) / "Qwen3.5-4B-UD-Q4_K_XL.gguf",
        "-p",
        test_question,
        "-st",
        "--reasoning",
        "off"
    ])


if __name__ == "__main__":
    main()