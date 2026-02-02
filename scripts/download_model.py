
import os
import urllib.request
from pathlib import Path

# Config
MODEL_URL = "https://huggingface.co/bartowski/Llama-3.2-3B-Instruct-GGUF/resolve/main/Llama-3.2-3B-Instruct-Q4_K_M.gguf"
MODELS_DIR = Path("models")
MODEL_FILENAME = "Llama-3.2-3B-Instruct-Q4_K_M.gguf"
DEST_PATH = MODELS_DIR / MODEL_FILENAME

def download_file():
    if not MODELS_DIR.exists():
        print(f"Creating directory: {MODELS_DIR}")
        MODELS_DIR.mkdir(parents=True, exist_ok=True)
        
    if DEST_PATH.exists():
        print(f"File already exists: {DEST_PATH}")
        return

    print(f"Downloading {MODEL_FILENAME} from {MODEL_URL}...")
    print("This may take a while depending on your internet connection.")
    
    try:
        urllib.request.urlretrieve(MODEL_URL, DEST_PATH)
        print(f"Successfully downloaded to {DEST_PATH}")
    except Exception as e:
        print(f"Failed to download: {e}")
        # Cleanup partial file
        if DEST_PATH.exists():
            DEST_PATH.unlink()

if __name__ == "__main__":
    download_file()
