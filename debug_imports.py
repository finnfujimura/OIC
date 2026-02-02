"""Debug script to test imports step by step."""

import sys
from pathlib import Path

print("Step 0: Basic Python OK")

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))
print("Step 1: Path setup OK")

print("Step 2: Importing config...")
try:
    from app import config
    print(f"  - Config OK, MODELS_DIR={config.MODELS_DIR}")
except Exception as e:
    print(f"  - FAILED: {e}")
    sys.exit(1)

print("Step 3: Importing logging...")
try:
    from app.util.log import info, error
    print("  - Logging OK")
except Exception as e:
    print(f"  - FAILED: {e}")
    sys.exit(1)

print("Step 4: Importing sounddevice...")
try:
    import sounddevice as sd
    print(f"  - sounddevice OK, default input={sd.default.device[0]}, output={sd.default.device[1]}")
except Exception as e:
    print(f"  - FAILED: {e}")
    sys.exit(1)

print("Step 5: Importing numpy...")
try:
    import numpy as np
    print(f"  - numpy OK, version={np.__version__}")
except Exception as e:
    print(f"  - FAILED: {e}")
    sys.exit(1)

print("Step 6: Importing keyboard (this may hang on some systems)...")
sys.stdout.flush()
try:
    import keyboard
    print("  - keyboard OK")
except Exception as e:
    print(f"  - FAILED: {e}")
    sys.exit(1)

print("Step 7: Importing audio modules...")
try:
    from app.audio import devices, record_audio, record_until_release, play_wav
    print("  - Audio modules OK")
except Exception as e:
    print(f"  - FAILED: {e}")
    sys.exit(1)

print("Step 8: Importing STT...")
try:
    from app.stt import transcribe
    print("  - STT OK")
except Exception as e:
    print(f"  - FAILED: {e}")
    sys.exit(1)

print("Step 9: Importing LLM...")
try:
    from app.llm import generate
    print("  - LLM OK")
except Exception as e:
    print(f"  - FAILED: {e}")
    sys.exit(1)

print("Step 10: Importing TTS...")
try:
    from app.tts import synthesize
    print("  - TTS OK")
except Exception as e:
    print(f"  - FAILED: {e}")
    sys.exit(1)

print("Step 11: Importing state...")
try:
    from app.state import ConversationState
    print("  - State OK")
except Exception as e:
    print(f"  - FAILED: {e}")
    sys.exit(1)

print("\n" + "=" * 40)
print("ALL IMPORTS SUCCESSFUL!")
print("=" * 40)
print("\nNow testing keyboard detection...")
print("Press SPACE (or Ctrl+C to exit)")

try:
    import time
    while True:
        if keyboard.is_pressed('space'):
            print("SPACE detected!")
            while keyboard.is_pressed('space'):
                time.sleep(0.05)
            print("SPACE released!")
        time.sleep(0.05)
except KeyboardInterrupt:
    print("\nDone!")
