#!/bin/bash
# Raspberry Pi 5 setup script

set -e

echo "=== Raspberry Pi 5 Setup ==="

# Check if running on Pi
if ! grep -q "Raspberry Pi" /proc/cpuinfo 2>/dev/null; then
    echo "Warning: This script is intended for Raspberry Pi"
    echo "Continuing anyway..."
fi

# System dependencies
echo ">> Installing system dependencies..."
sudo apt-get update
sudo apt-get install -y \
    python3-pip \
    python3-venv \
    portaudio19-dev \
    libsndfile1 \
    cmake \
    build-essential

# Create NVMe models directory if available
if [ -d "/mnt/nvme" ]; then
    echo ">> NVMe detected, creating models directory..."
    sudo mkdir -p /mnt/nvme/models
    sudo chown $USER:$USER /mnt/nvme/models
    MODELS_DIR="/mnt/nvme/models"
else
    MODELS_DIR="./models"
    mkdir -p "$MODELS_DIR"
fi

# Python environment
echo ">> Setting up Python environment..."
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

# Download models
echo ">> Downloading models..."
bash scripts/download_models.sh "$MODELS_DIR"

echo ""
echo "=== Pi Setup Complete ==="
echo ""
echo "Models directory: $MODELS_DIR"
echo ""
echo "Next steps:"
echo "1. Build whisper.cpp with ARM optimizations"
echo "2. Build llama.cpp with ARM optimizations"
echo "3. Install piper for ARM"
echo "4. Download an LLM model to $MODELS_DIR/model.gguf"
echo "5. Test with: python app/main.py --list-devices"
