#!/bin/bash
# Download models for the offline voice field assistant

set -e

MODELS_DIR="${1:-./models}"
mkdir -p "$MODELS_DIR"

echo "=== Downloading Models to $MODELS_DIR ==="

# Whisper base.en model for STT
echo ""
echo ">> Downloading Whisper base.en model..."
WHISPER_MODEL="$MODELS_DIR/ggml-base.en.bin"
if [ ! -f "$WHISPER_MODEL" ]; then
    curl -L -o "$WHISPER_MODEL" \
        "https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-base.en.bin"
    echo "   Downloaded: $WHISPER_MODEL"
else
    echo "   Already exists: $WHISPER_MODEL"
fi

# Piper TTS model (en_US-lessac-medium)
echo ""
echo ">> Downloading Piper TTS model..."
PIPER_MODEL="$MODELS_DIR/en_US-lessac-medium.onnx"
PIPER_CONFIG="$MODELS_DIR/en_US-lessac-medium.onnx.json"
if [ ! -f "$PIPER_MODEL" ]; then
    curl -L -o "$PIPER_MODEL" \
        "https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/lessac/medium/en_US-lessac-medium.onnx"
    curl -L -o "$PIPER_CONFIG" \
        "https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/lessac/medium/en_US-lessac-medium.onnx.json"
    echo "   Downloaded: $PIPER_MODEL"
else
    echo "   Already exists: $PIPER_MODEL"
fi

# LLM model (user needs to provide or download separately)
echo ">> LLM Model (Llama 3.2 3B)"
LLM_MODEL="$MODELS_DIR/Llama-3.2-3B-Instruct-Q4_K_M.gguf"
if [ ! -f "$LLM_MODEL" ]; then
    echo "   Downloading Llama 3.2 3B..."
    curl -L -o "$LLM_MODEL" \
        "https://huggingface.co/bartowski/Llama-3.2-3B-Instruct-GGUF/resolve/main/Llama-3.2-3B-Instruct-Q4_K_M.gguf"
    echo "   Downloaded: $LLM_MODEL"
else
    echo "   Found: $LLM_MODEL"
fi

echo ""
echo "=== Model Download Complete ==="
echo ""
echo "Next steps:"
echo "1. Install whisper.cpp: https://github.com/ggerganov/whisper.cpp"
echo "2. Install llama.cpp: https://github.com/ggerganov/llama.cpp"
echo "3. Install piper: https://github.com/rhasspy/piper"
echo "4. Download an LLM model if not already done"
echo "5. Set binary paths in environment or app/config.py"
