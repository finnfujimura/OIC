"""Audio recording functionality."""

import wave
import time
from pathlib import Path
from typing import Callable, Optional

import numpy as np
import sounddevice as sd

from app import config
from app.util.log import info, warn
from app.util.files import temp_wav_path


def record_audio(
    duration: float,
    output_path: Optional[Path] = None,
    device: Optional[int] = None,
) -> Path:
    """
    Record audio for a fixed duration.

    Args:
        duration: Recording duration in seconds
        output_path: Optional output WAV path (auto-generated if None)
        device: Optional input device ID

    Returns:
        Path to recorded WAV file
    """
    if output_path is None:
        output_path = temp_wav_path("rec")

    info("Recording", duration=f"{duration}s", device=device)

    frames = int(duration * config.SAMPLE_RATE)
    audio = sd.rec(
        frames,
        samplerate=config.SAMPLE_RATE,
        channels=config.CHANNELS,
        dtype=config.DTYPE,
        device=device,
    )
    sd.wait()

    _save_wav(audio, output_path)
    info("Recording saved", path=str(output_path))

    return output_path


def record_until_release(
    is_pressed: Callable[[], bool],
    output_path: Optional[Path] = None,
    device: Optional[int] = None,
    max_duration: float = 30.0,
) -> Path:
    """
    Record audio until key is released.

    Args:
        is_pressed: Callable that returns True while key is pressed
        output_path: Optional output WAV path (auto-generated if None)
        device: Optional input device ID
        max_duration: Maximum recording duration in seconds

    Returns:
        Path to recorded WAV file
    """
    if output_path is None:
        output_path = temp_wav_path("rec")

    info("Recording (hold to speak)...", device=device)

    chunks = []
    chunk_size = int(config.SAMPLE_RATE * 0.1)  # 100ms chunks
    start_time = time.time()

    with sd.InputStream(
        samplerate=config.SAMPLE_RATE,
        channels=config.CHANNELS,
        dtype=config.DTYPE,
        device=device,
    ) as stream:
        while is_pressed():
            if time.time() - start_time > max_duration:
                warn("Max recording duration reached")
                break

            data, _ = stream.read(chunk_size)
            chunks.append(data.copy())

    if not chunks:
        warn("No audio recorded")
        # Create a short silent file
        chunks.append(np.zeros((chunk_size, config.CHANNELS), dtype=config.DTYPE))

    audio = np.concatenate(chunks, axis=0)
    duration = len(audio) / config.SAMPLE_RATE

    _save_wav(audio, output_path)
    info("Recording saved", path=str(output_path), duration=f"{duration:.1f}s")

    return output_path


def _save_wav(audio: np.ndarray, path: Path) -> None:
    """Save numpy audio array to WAV file."""
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(config.CHANNELS)
        wf.setsampwidth(2)  # 16-bit = 2 bytes
        wf.setframerate(config.SAMPLE_RATE)
        wf.writeframes(audio.tobytes())
