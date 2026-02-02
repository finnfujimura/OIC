"""Debug script to test keyboard detection."""

import sys
import time

print("=" * 50)
print("KEYBOARD DEBUG")
print("=" * 50)

if sys.platform == "win32":
    import keyboard

    print("\nKeyboard module loaded.")
    print("Testing key detection...")
    print("\nPress SPACE to test (or Ctrl+C to exit)")

    while True:
        try:
            if keyboard.is_pressed('space'):
                print(f"[{time.strftime('%H:%M:%S')}] SPACE PRESSED - holding...")
                while keyboard.is_pressed('space'):
                    time.sleep(0.05)
                print(f"[{time.strftime('%H:%M:%S')}] SPACE RELEASED")
            time.sleep(0.05)
        except KeyboardInterrupt:
            print("\nExiting...")
            break
else:
    print("Not on Windows - using pynput")
