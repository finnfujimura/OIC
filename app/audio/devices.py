"""Audio device discovery and selection."""

from typing import Optional
import sounddevice as sd

from app.util.log import warn


def list_devices() -> list[dict]:
    """
    List all available audio devices.

    Returns:
        List of device info dicts with id, name, inputs, outputs
    """
    devices = sd.query_devices()
    result = []

    for i, dev in enumerate(devices):
        result.append({
            "id": i,
            "name": dev["name"],
            "inputs": dev["max_input_channels"],
            "outputs": dev["max_output_channels"],
            "sample_rate": dev["default_samplerate"],
        })

    return result


def print_devices() -> None:
    """Print formatted list of audio devices."""
    devices = list_devices()

    print("\n=== Audio Devices ===\n")
    print("Input devices:")
    for dev in devices:
        if dev["inputs"] > 0:
            print(f"  [{dev['id']:2}] {dev['name']} ({dev['inputs']} ch)")

    print("\nOutput devices:")
    for dev in devices:
        if dev["outputs"] > 0:
            print(f"  [{dev['id']:2}] {dev['name']} ({dev['outputs']} ch)")

    defaults = sd.query_devices()
    default_in = sd.default.device[0]
    default_out = sd.default.device[1]
    print(f"\nDefaults: input={default_in}, output={default_out}")


def get_default_input() -> Optional[int]:
    """Get the default input device ID."""
    try:
        device_id = sd.default.device[0]
        if device_id is not None and device_id >= 0:
            return int(device_id)
    except Exception as e:
        warn("Could not get default input device", error=str(e))
    return None


def get_default_output() -> Optional[int]:
    """Get the default output device ID."""
    try:
        device_id = sd.default.device[1]
        if device_id is not None and device_id >= 0:
            return int(device_id)
    except Exception as e:
        warn("Could not get default output device", error=str(e))
    return None


def validate_device(device_id: int, require_input: bool = False, require_output: bool = False) -> bool:
    """Check if a device ID is valid and meets requirements."""
    try:
        dev = sd.query_devices(device_id)
        if require_input and dev["max_input_channels"] < 1:
            return False
        if require_output and dev["max_output_channels"] < 1:
            return False
        return True
    except Exception:
        return False
