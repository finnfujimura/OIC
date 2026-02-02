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
echo ""
echo ">> LLM Model"
LLM_MODEL="$MODELS_DIR/model.gguf"
if [ ! -f "$LLM_MODEL" ]; then
    echo "   No LLM model found at: $LLM_MODEL"
    echo "   Please download a GGUF model (2B-3B Q4_K_M recommended) and place it at:"
    echo "   $LLM_MODEL"
    echo ""
    echo "   Suggested models:"
    echo "   - Phi-3-mini-4k-instruct (3.8B): https://huggingface.co/microsoft/Phi-3-mini-4k-instruct-gguf"
    echo "   - Gemma-2B: https://huggingface.co/google/gemma-2b-it-GGUF"
    echo "   - TinyLlama-1.1B: https://huggingface.co/TheBloke/TinyLlama-1.1B-Chat-v1.0-GGUF"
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
