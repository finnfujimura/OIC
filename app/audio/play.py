"""Audio playback functionality."""

import wave
from pathlib import Path
from typing import Optional

import numpy as np
import sounddevice as sd

from app.util.log import info, error


def play_wav(
    wav_path: Path,
    device: Optional[int] = None,
    blocking: bool = True,
) -> bool:
    """
    Play a WAV file.

    Args:
        wav_path: Path to WAV file
        device: Optional output device ID
        blocking: Wait for playback to complete

    Returns:
        True if playback started successfully
    """
    if not wav_path.exists():
        error("WAV file not found", path=str(wav_path))
        return False

    try:
        with wave.open(str(wav_path), "rb") as wf:
            sample_rate = wf.getframerate()
            channels = wf.getnchannels()
            sample_width = wf.getsampwidth()
            frames = wf.readframes(wf.getnframes())

        # Convert bytes to numpy array
        if sample_width == 2:
            dtype = np.int16
        elif sample_width == 4:
            dtype = np.int32
        else:
            dtype = np.int16

        audio = np.frombuffer(frames, dtype=dtype)

        if channels > 1:
            audio = audio.reshape(-1, channels)

        duration = len(audio) / sample_rate / (channels if audio.ndim == 1 else 1)
        info("Playing audio", path=str(wav_path), duration=f"{duration:.1f}s")

        sd.play(audio, samplerate=sample_rate, device=device)

        if blocking:
            sd.wait()

        return True

    except Exception as e:
        error("Playback failed", err=str(e))
        return False


def stop_playback() -> None:
    """Stop any currently playing audio."""
    sd.stop()
