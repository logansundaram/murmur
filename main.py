#high level script that goes in a loop
# ask -> that is then recorded -> then it is transcribed -> then fed to llm -> repeat
from record import record
from transcribe import transcribe
from answer import answer
from pathlib import Path
import subprocess

txt_folder = Path(__file__).parent / "transcriptions"


def start_servers():
    #need to look through the command later
    subprocess.run("""
        ~/tools/llama.cpp/build/bin/llama-server -m $LLM_MODELS_DIR/Qwen3.5-4B-UD-Q4_K_XL.gguf --reasoning off -c 4096 -np 1 --port 8080 > /tmp/llama-server.log 2>&1 &
        ~/tools/whisper.cpp/build/bin/whisper-server -m $AUDIO_MODELS_DIR/ggml-large-v3-turbo.bin --port 8081 > /tmp/whisper-server.log 2>&1 &
        curl -sf --retry 60 --retry-delay 1 --retry-all-errors -o /dev/null http://127.0.0.1:8080/health &&
        curl -sf --retry 60 --retry-delay 1 --retry-all-errors -o /dev/null http://127.0.0.1:8081/health
        """, shell=True, check=True)    
    return 0

def kill_servers():
    subprocess.run(["pkill", "-x", "llama-server|whisper-server"])

def main():
    start_servers()
    while True:
        wav_filename = record()
        txt_filename = transcribe(wav_filename)
        
        with open(txt_folder / (Path(txt_filename).stem + ".txt"), "r", encoding="utf-8") as file:
            llm_question = file.read()
            print(llm_question)
        answer(llm_question)
    kill_servers()



if __name__ == "__main__":
    main()