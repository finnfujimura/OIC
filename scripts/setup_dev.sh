#!/bin/bash
# Development environment setup for Windows/Linux

set -e

echo "=== Setting up Development Environment ==="

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo ">> Creating virtual environment..."
    python -m venv venv
fi

# Activate and install dependencies
echo ">> Installing Python dependencies..."
if [[ "$OSTYPE" == "msys" ]] || [[ "$OSTYPE" == "win32" ]]; then
    source venv/Scripts/activate
else
    source venv/bin/activate
fi

pip install --upgrade pip
pip install -r requirements.txt

# Create directories
echo ">> Creating directories..."
mkdir -p models temp

# Download models
echo ""
echo ">> Downloading models..."
bash scripts/download_models.sh ./models

echo ""
echo "=== Setup Complete ==="
echo ""
echo "To activate the environment:"
if [[ "$OSTYPE" == "msys" ]] || [[ "$OSTYPE" == "win32" ]]; then
    echo "  source venv/Scripts/activate"
else
    echo "  source venv/bin/activate"
fi
echo ""
echo "To run the assistant:"
echo "  python app/main.py"
echo ""
echo "To list audio devices:"
echo "  python app/main.py --list-devices"
