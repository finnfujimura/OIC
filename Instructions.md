# Engineering LLM Handoff — Offline Voice Field Assistant (Pi v1)

## Goal

Build a **lightweight, fully offline voice assistant** designed to run on **Raspberry Pi 5 (16GB RAM)** with optional NVMe SSD storage. (currently testing on Windows 11)

Core interaction loop:

**Push-to-talk → record WAV → Speech-to-Text → LLM reasoning → Text-to-Speech → playback**

This system must:
- Work **completely offline**
- Be **resource-efficient**
- Be **portable** between laptop development and Raspberry Pi deployment
- Use **small local models (2B–3B LLM range)**

---

## Core Architecture

**Orchestrator Language:** Python 3 (minimal dependencies)

**Back-end inference engines (CLI-based):**
- **STT:** `whisper.cpp`
- **LLM:** `llama.cpp` (GGUF quantized model)
- **TTS:** `piper`

All heavy compute must run in these native binaries. Python only coordinates.

---

## Repository Structure

project_root/
app/
main.py
config.py
state.py

prompts/
  system.txt
  field_mode.txt

audio/
  record.py
  play.py
  devices.py

stt/
  whispercpp.py

llm/
  llamacpp.py

tts/
  piper.py

util/
  log.py
  files.py
scripts/
setup_dev.sh
setup_pi.sh
download_models.sh

bench/
run_bench.py
prompts.jsonl

README.md
requirements.txt


---

## Runtime Behavior

### Push-to-Talk Loop (v1)

- Idle state: prints `"Hold SPACE to talk"`
- SPACE key down → begin recording microphone input
- SPACE key up → stop recording and process:
  1. Run STT
  2. Send transcript to LLM
  3. Convert LLM response to speech
  4. Play audio
- Return to idle

---

## Audio Requirements

- Record format: **Mono, 16 kHz, 16-bit PCM WAV**
- Playback format: WAV
- Provide device selection capability (`--list-devices`)

---

## Backend Wrappers

### 1. Speech-to-Text — whisper.cpp

Wrapper: `stt/whispercpp.py`

**Inputs**
- WAV file path

**Outputs**
- Transcript string
- STT processing time (ms)

**Notes**
- Use `base.en` model initially
- No diarization
- Handle empty transcripts gracefully

---

### 2. LLM Inference — llama.cpp

Wrapper: `llm/llamacpp.py`

**Model Requirements**
- 2B–3B parameter instruct model
- GGUF format
- Quantization: **Q4_K_M** (default)

**Inputs**
- Full prompt (system + user)

**Outputs**
- Assistant reply text
- Inference time (ms)
- Tokens/sec if available

**Generation Settings**
- Temperature: 0.2–0.5
- Max tokens: 160–220
- Context size: 2048–4096

---

### 3. Text-to-Speech — Piper

Wrapper: `tts/piper.py`

**Inputs**
- Text string

**Outputs**
- WAV file path
- TTS time (ms)

---

## Prompting Contract (“Field Mode”)

### `system.txt`

Assistant must:
- Be concise and action-oriented
- Use structured output:
  1. One-line assessment
  2. Numbered steps (max 6–8)
  3. One clarifying question (optional)
  4. Red-flag warning signs (optional)
- Avoid speculation
- Recommend seeking professional help when appropriate

### `field_mode.txt`

Enforce formatting strictly:

Assessment: ...
Steps:

...

...
Question: ...
Red flags: ...


---

## Configuration File (`config.py`)

Must define:
- Paths to binaries and models
- Audio device indices
- LLM settings (temperature, tokens, context)
- Recording limits (max seconds)

Default model paths should support:
- NVMe mount `/mnt/nvme/models/`
- Fallback to `./models/`

---

## Development Phases

### Phase 0 — Backend Verification
Confirm each CLI tool works independently.

### Phase 1 — End-to-End Voice Loop
Implement full push-to-talk pipeline on laptop.

### Phase 2 — Raspberry Pi Setup
Provide `scripts/setup_pi.sh` to:
- Install dependencies
- Build whisper.cpp & llama.cpp
- Install Piper
- Configure audio

### Phase 3 — Benchmarking
Implement `bench/run_bench.py` to measure:
- STT time
- LLM time
- TTS time
- Total latency

---

## Minimal Python Dependencies

sounddevice
numpy
pynput OR keyboard


Avoid heavy ML frameworks.

---

## Raspberry Pi Notes (for later integration)

- GPIO button replaces keyboard input
- Prefer NVMe SSD for models
- Ensure stable 5V/5A power supply

---

## Acceptance Criteria

System is complete when:

- Holding space records speech
- Releasing space triggers processing
- Spoken reply is heard
- Logs are saved locally
- Runs without internet
- Uses only local inference binaries

---

## Engineering Guidance

- Keep code simple and modular
- Prefer subprocess calls over embedded ML libraries
- Build for reliability over features
- Document all setup steps clearly in README