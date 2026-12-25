# murmur

A small, local-first voice recorder. Press the button and it records. Later, your own computer turns each recording into a markdown note that Claude Code can read and work with.

It's for the things worth keeping that rarely get written down: lab and experiment logs, classes, meetings and passing thoughts.

murmur is also a learning project. It covers the whole signal chain from microphone to text: DSP and RTL, analog and power, mixed-signal PCB design, embedded firmware, and evaluating speech models. Each stage is measured, not just demoed.

## Goals

- **Mic only, on purpose.** One button, one LED, one microphone. No camera, no flashlight, no screen. The device does one job well enough to beat taking out a phone.
- **Small and well made.** Pocket-sized, ending in a machined aluminium case.
- **Local first.** Audio never leaves your own devices. Transcription runs on your own GPU. No cloud services or accounts.
- **Useful from day one.** The pipeline also accepts phone voice memos, so it's useful before the hardware exists.
- **Measured.** Every design decision is backed by a number: word error rate, noise floor, current draw, runtime.

### Non-goals

- Transcribing on the device. The microcontroller only records.
- A camera. A test on the prototype (see *Open questions*) decides whether one is ever added.
- A flashlight. If it's ever built, it'll be a separate project.

## How it works

```
 [ murmur ] ──USB / Wi-Fi──┐
 [ phone voice memos ] ────┼──► inbox ──► VAD ──► whisper.cpp ──► notes/*.md ◄── Claude Code
 [ phone photos ] ─────────┘    (PC)     (trim    (GPU)            one per
   (matched by timestamp)                silence)                   recording
```

1. **Record.** The device records 16 kHz mono 16-bit WAV to microSD, named `YYYY-MM-DD_HHMM_<tag>.wav`.
2. **Sync.** Files reach the PC's inbox, first by USB mass storage, later over Wi-Fi while charging. Phone voice memos and photos go into the same inbox.
3. **Preprocess.** Voice activity detection (VAD) removes silence, so Whisper doesn't invent text during quiet stretches.
4. **Transcribe.** whisper.cpp with CUDA, using a prompt of technical vocabulary.
5. **Write the note.** Markdown with frontmatter (see below). Phone photos taken during a recording are linked into its note by timestamp.
6. **Use.** Claude Code reads `notes/`: "summarize today's class", "what did I change in yesterday's experiment?"

### Signal chain

Each stage is built at the level where it belongs:

```
mic ──PDM──► decimation ──► VAD ──────────► storage ──► speech-to-text ──► structured note
             [RTL/FPGA]     [RTL vs. MCU]   [MCU+SD]    [GPU]              [local LLM]
```

## Note format

```markdown
---
date: 2026-12-18T14:30
tag: class
duration: 01:12:04
source: 2026-12-18_1430_class.wav
device: murmur        # murmur | phone
model: ggml-large-v3-turbo
photos: [2026-12-18_1442.jpg]
---

<transcript>
```

Lab logs also get structured fields (setup, what changed, result), extracted by a local LLM and checked against a schema. `notes/CLAUDE.md` tells Claude Code how the folder is laid out and how to query it. **Settle the format before you have months of notes**, because changing it later means migrating all of them.

**Tags:** say the tag at the start of a recording ("tag: lab"). The transcriber reads it from the text, so no second button is needed.

## Hardware

| Block | Prototype | Own PCB (Rev A onward) |
|---|---|---|
| Microcontroller | Seeed XIAO ESP32S3 Sense | ESP32-S3 module (WROOM-1U with U.FL connector to a flex antenna at the case window), not the bare chip |
| Microphone | Built-in PDM MEMS mic | I2S MEMS (ICS-43434) or PDM through the FPGA decimator |
| Storage | microSD (SPI) | microSD; choosing SPI vs. 4-bit SDMMC; bulk capacitance for current spikes |
| Clock | Set from the PC at every sync | Low-power RTC (e.g. RV-3028) with a backup cap |
| Power | Board's built-in charger | Charger with power-path; regulator choice (LDO vs. buck-boost) driven by Wi-Fi peak current and the 4.2 → 3.0 V cell range; switched battery-voltage divider or a fuel gauge |
| USB | USB-C on the board | USB-C, 5.1 kΩ CC pull-downs, ESD protection, native USB on the S3 |
| Controls | Button and LED | One button on an RTC GPIO so it can wake from deep sleep; status LED |
| Enclosure | 3D-printed | CNC-machined, anodized aluminium |

**Battery:** sized from the average current measured in Phase 1, not guessed.

### Firmware requirements

- **No lost audio.** DMA into a ring buffer in PSRAM, written to SD in large blocks, to survive SD write stalls of hundreds of milliseconds.
- **Survives power loss.** Update the WAV header periodically or split recordings into files of N minutes, and repair unfinished files at boot.
- **Correct timestamps.** No file is ever dated 1970.
- **Low idle current.** Deep sleep between recordings; the radio is off while recording.

### Enclosure

- A non-metal window or slot so Wi-Fi can get out of the aluminium (measure RSSI against slot size and position).
- A sealed acoustic port lined up with the mic (check whether the mic is top- or bottom-port; a bottom-port mic needs a hole through the PCB and a gasket).
- A soft mic mount so handling noise doesn't travel through the case.

### PCB rules

- 4 layers with a solid ground plane.
- A jumper in every power rail (0 Ω resistor or solder bridge) for measuring current.
- Test points on every rail and on I2S, SPI and UART.
- Fine-pitch parts and MEMS mics assembled by the fab (PCBA). No flux cleaning near the mics.
- The FPGA stays on a dev board until Rev B.

## Measured specs

Targets are set after Phase 1, from real use.

| Metric | Target | Measured |
|---|---|---|
| Recording runtime | — | — |
| Sleep current | — | — |
| Average current while recording | — | — |
| Noise floor (dBFS), 3D-printed / aluminium case | — | — |
| WER on own evaluation set (lab / lecture) | — | — |
| Time from plugging in to notes ready | — | — |
| Wi-Fi RSSI through the case | — | — |

## Roadmap

Each phase ends in something you can use and a write-up, so the project is complete wherever it stops.

### Phase 0: PC prototype ✅
- [x] whisper.cpp built with CUDA; model downloaded
- [x] Live mic transcription through `whisper-server` (`main.py`; see `HOW-IT-WORKS.md`)

### Phase 1: A usable recorder
- [ ] File → markdown transcriber with frontmatter
- [ ] Inbox watcher (device files + phone voice memos)
- [ ] VAD preprocessing
- [ ] `notes/CLAUDE.md`
- [ ] Spoken tags
- [ ] Breadboard recorder: button → WAV on microSD
- [ ] PSRAM ring buffer, crash-safe WAV, time set from the PC
- [ ] Evaluation set: ~30 min of own audio, hand-corrected
- [ ] WER harness
- [ ] Model / quantization sweep: large-v3 vs. large-v3-turbo × q5_0 / q8_0 / f16 (WER, real-time factor, VRAM)
- [ ] Vocabulary prompting, measured on technical terms
- [ ] Phone photos linked into notes by timestamp
- [ ] Current profile and battery runtime on the prototype
- [ ] Camera test (see *Open questions*)

### Phase 2: RTL PDM decimator
- [ ] Python/numpy golden model (CIC + droop compensation, optional halfband stages)
- [ ] SystemVerilog implementation; fixed-point bit growth N·log₂(RM) worked out
- [ ] cocotb testbench, bit-exact against the golden model
- [ ] Running on an iCE40 UP5K: PDM mic → FPGA → I2S → ESP32
- [ ] Measured SNR vs. the ESP32's built-in PDM handling

### Phase 3: Rev A PCB
- [ ] Each chosen part checked on a breakout board first
- [ ] Rev A: large board, all jumpers and test points, no size limits
- [ ] Current profile, runtime and noise floor on Rev A

### Phase 4: Co-design and the real enclosure
- [ ] RTL voice detector with a wake line; ESP32 asleep until speech
- [ ] Small int8 voice-detection model on the ESP32-S3 (ESP-NN / TFLite Micro)
- [ ] Comparison table: RTL vs. MCU vs. none (current draw, speech missed, runtime, storage)
- [ ] Rev B: shrunk to fit the enclosure
- [ ] Wi-Fi sync while charging

### Later / optional
- [ ] Analog front end: electret or analog MEMS mic → op-amp preamp → anti-aliasing filter → audio ADC, measured against the PDM path
- [ ] Decimator + voice detector fabricated through Tiny Tapeout
- [ ] Aluminium enclosure
- [ ] Rev C

## Decisions

| Decision | Why |
|---|---|
| Mic only | Bulk from a camera or light reduces how often it's carried; the phone does both jobs better; the audio chain already has enough depth |
| Photos come from the phone | Matched to recordings by timestamp; no new hardware |
| ESP32-S3 module, not the bare chip | Avoids RF matching, the crystal, flash routing and certification |
| FPGA off the first board | Needs its own 1.2 V core rail and configuration flash |
| Battery sized from measurement | Runtime ≈ capacity ÷ average current, and the average current isn't known yet |

## Open questions

- **Camera.** Use the Sense's OV2640 with a double-press for two weeks. Add a camera only if (1) you press it more often than you reach for your phone, *and* (2) the smallest text you care about comes out at ≥10 px from your usual seat. Decide when doing Rev A's pin assignments whether to keep ~16 GPIOs free for a DVP camera.
- **Speaker separation** for meetings (diarization).
- **Regulator:** LDO vs. buck-boost, decided from measured noise and runtime.

## Running the PC prototype

```bash
# terminal 1: speech-to-text server (loads the model onto the GPU once)
~/tools/whisper.cpp/build/bin/whisper-server -m "$AUDIO_MODELS_DIR/ggml-large-v3-turbo.bin" --port 8178

# terminal 2: live transcription from the mic
.venv/bin/python main.py
```

## A note on consent

Recording other people often requires their permission, and some schools, courses and workplaces don't allow it. Ask before recording meetings or classes, and check course policies on recording lectures.