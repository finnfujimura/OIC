"""Configuration for the offline voice field assistant."""

import os
from pathlib import Path

# Base paths
PROJECT_ROOT = Path(__file__).parent.parent
APP_DIR = Path(__file__).parent
MODELS_DIR = Path("/mnt/nvme/models") if Path("/mnt/nvme/models").exists() else PROJECT_ROOT / "models"

# Binary paths
BIN_DIR = PROJECT_ROOT / "bin"
WHISPER_CPP_PATH = os.environ.get("WHISPER_CPP_PATH", str(BIN_DIR / "whisper" / "Release" / "whisper-cli.exe"))
LLAMA_CPP_PATH = os.environ.get("LLAMA_CPP_PATH", str(BIN_DIR / "llama" / "llama-cli.exe"))
PIPER_PATH = os.environ.get("PIPER_PATH", str(BIN_DIR / "piper" / "piper" / "piper.exe"))

# Model paths
WHISPER_MODEL = os.environ.get("WHISPER_MODEL", str(MODELS_DIR / "ggml-base.en.bin"))
LLM_MODEL = os.environ.get("LLM_MODEL", str(MODELS_DIR / "Llama-3.2-3B-Instruct-Q4_K_M.gguf"))
PIPER_MODEL = os.environ.get("PIPER_MODEL", str(MODELS_DIR / "en_US-lessac-medium.onnx"))
PIPER_CONFIG = os.environ.get("PIPER_CONFIG", str(MODELS_DIR / "en_US-lessac-medium.onnx.json"))

# Audio settings
SAMPLE_RATE = 16000
CHANNELS = 1
DTYPE = "int16"
AUDIO_FORMAT = "wav"

# LLM settings
LLM_TEMPERATURE = 0.3
LLM_MAX_TOKENS = 180
LLM_CONTEXT_SIZE = 2048
LLM_THREADS = 4

# Paths for temp files
TEMP_DIR = PROJECT_ROOT / "temp"
TEMP_DIR.mkdir(exist_ok=True)

# Prompt paths
PROMPTS_DIR = APP_DIR / "prompts"
SYSTEM_PROMPT_PATH = PROMPTS_DIR / "system.txt"
FIELD_MODE_PATH = PROMPTS_DIR / "field_mode.txt"

# Push-to-talk key
PTT_KEY = "space"

# Logging
LOG_LEVEL = os.environ.get("LOG_LEVEL", "INFO")

# RAG settings
KNOWLEDGE_SOURCE_DIR = PROJECT_ROOT / "knowledge_source"
KNOWLEDGE_INDEX_PATH = MODELS_DIR / "knowledge" / "bm25_index.json"
RAG_TOP_K = 3  # Number of chunks to retrieve

